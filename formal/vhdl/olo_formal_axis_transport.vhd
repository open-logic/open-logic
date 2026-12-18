---------------------------------------------------------------------------------------------------
-- Copyright (c) 2026 by Oliver Bruendler
-- Authors: Oliver Bruendler
---------------------------------------------------------------------------------------------------

---------------------------------------------------------------------------------------------------
-- Description
---------------------------------------------------------------------------------------------------
-- Formal data integrity checker for entities transporting AXI4-Stream like transactions 1:1 from
-- input to output (no loss, duplication or reordering). Formal verification only.
--
-- Documentation:
-- https://github.com/open-logic/open-logic/blob/main/doc/Formal.md

---------------------------------------------------------------------------------------------------
-- Libraries
---------------------------------------------------------------------------------------------------
library ieee;
    use ieee.std_logic_1164.all;
    use ieee.numeric_std.all;

---------------------------------------------------------------------------------------------------
-- Entity
---------------------------------------------------------------------------------------------------
entity olo_formal_axis_transport is
    generic (
        Width_g    : positive;
        Capacity_g : natural
    );
    port (
        Clk       : in    std_logic;
        Rst       : in    std_logic;
        In_Valid  : in    std_logic;
        In_Ready  : in    std_logic := '1';
        In_Data   : in    std_logic_vector(Width_g-1 downto 0);
        Out_Valid : in    std_logic;
        Out_Ready : in    std_logic := '1';
        Out_Data  : in    std_logic_vector(Width_g-1 downto 0)
    );
end entity;

---------------------------------------------------------------------------------------------------
-- Architecture
---------------------------------------------------------------------------------------------------
architecture sim of olo_formal_axis_transport is

    -- Counter width: one bit more than required for Capacity_g (detects overflows without wrapping)
    function cntWidth (capacity : natural) return positive is
        variable Width_v : positive := 1;
    begin

        while 2**Width_v <= capacity loop
            Width_v := Width_v + 1;
        end loop;

        return Width_v + 1;
    end function;

    constant CntWidth_c : positive := cntWidth(Capacity_g);

    -- Transaction counters
    signal InCnt  : unsigned(CntWidth_c-1 downto 0) := (others => '0');
    signal OutCnt : unsigned(CntWidth_c-1 downto 0) := (others => '0');
    signal Level  : unsigned(CntWidth_c-1 downto 0);

    -- Tracked transaction (index chosen freely by the solver)
    signal TrkIdx     : unsigned(CntWidth_c-1 downto 0);
    signal TrkData    : std_logic_vector(Width_g-1 downto 0);
    signal TrkDataNow : std_logic_vector(Width_g-1 downto 0);
    signal InTrk      : std_logic;
    signal OutTrk     : std_logic;
    signal LevelOk    : std_logic;
    signal LevelFull  : std_logic;

    attribute anyconst : boolean;
    attribute anyconst of TrkIdx : signal is true;

begin

    -- *** Helper logic ***
    p_track : process (Clk) is
    begin
        if rising_edge(Clk) then
            if In_Valid = '1' and In_Ready = '1' then
                InCnt <= InCnt + 1;
                if InCnt = TrkIdx then
                    TrkData <= In_Data;
                end if;
            end if;
            if Out_Valid = '1' and Out_Ready = '1' then
                OutCnt <= OutCnt + 1;
            end if;
            if Rst = '1' then
                InCnt  <= (others => '0');
                OutCnt <= (others => '0');
            end if;
        end if;
    end process;

    Level <= InCnt - OutCnt;

    -- Tracked transaction at input and output
    InTrk  <= '1' when In_Valid = '1' and In_Ready = '1' and InCnt = TrkIdx else '0';
    OutTrk <= '1' when Out_Valid = '1' and Out_Ready = '1' and Rst = '0' and OutCnt = TrkIdx else '0';

    -- Bypass for zero latency (tracked input and output in the same cycle)
    TrkDataNow <= In_Data when InTrk = '1' else TrkData;

    LevelOk   <= '1' when Level <= Capacity_g else '0';
    LevelFull <= '1' when Level = Capacity_g else '0';

    -- vsg_off comment_010
    -- The property directives are comments, VSG cannot determine their indentation before the end of the architecture

    -- *** Properties ***
    -- psl default clock is rising_edge(Clk);

    -- No output without input, never more transactions in flight than Capacity_g
    -- psl p_level : assert always LevelOk;

    -- No data loss, duplication or reordering
    -- psl p_data : assert always OutTrk -> (Out_Data = TrkDataNow);

    -- Capacity_g transactions in flight is reachable
    -- psl c_full : cover {LevelFull};

    -- vsg_on comment_010

end architecture;
