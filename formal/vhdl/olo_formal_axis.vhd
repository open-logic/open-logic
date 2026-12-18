---------------------------------------------------------------------------------------------------
-- Copyright (c) 2026 by Oliver Bruendler
-- Authors: Oliver Bruendler
---------------------------------------------------------------------------------------------------

---------------------------------------------------------------------------------------------------
-- Description
---------------------------------------------------------------------------------------------------
-- Formal protocol checker for AXI4-Stream like (valid/ready) interfaces. Assumes the protocol for
-- inputs and asserts it for outputs of the entity under verification. Formal verification only.
--
-- Documentation:
-- https://github.com/open-logic/open-logic/blob/main/doc/Formal.md

---------------------------------------------------------------------------------------------------
-- Libraries
---------------------------------------------------------------------------------------------------
library ieee;
    use ieee.std_logic_1164.all;

---------------------------------------------------------------------------------------------------
-- Entity
---------------------------------------------------------------------------------------------------
entity olo_formal_axis is
    generic (
        Width_g              : positive;
        IsInput_g            : boolean;
        HasReady_g           : boolean := true;
        ValidLowAfterReset_g : boolean := false
    );
    port (
        Clk   : in    std_logic;
        Rst   : in    std_logic;
        Valid : in    std_logic;
        Ready : in    std_logic := '1';
        Data  : in    std_logic_vector(Width_g-1 downto 0)
    );
end entity;

---------------------------------------------------------------------------------------------------
-- Architecture
---------------------------------------------------------------------------------------------------
architecture sim of olo_formal_axis is

begin

    -- psl default clock is rising_edge(Clk);

    -- Transfers happen
    -- psl c_transfer : cover {Valid = '1' and Ready = '1' and Rst = '0'};

    -- vsg_off comment_010
    -- The property directives are comments, VSG cannot determine their indentation inside generate statements

    -- *** Input: Assume protocol ***
    g_input : if IsInput_g and HasReady_g generate

        -- Valid and Data stable until handshake
        -- psl a_valid_stable : assume always (Valid and not Ready and not Rst) -> next Valid;
        -- psl a_data_stable  : assume always (Valid and not Ready and not Rst) -> next stable(Data);

    end generate;

    -- *** Output: Assert protocol ***
    g_output : if not IsInput_g and HasReady_g generate

        -- Valid and Data stable until handshake
        -- psl p_valid_stable : assert always (Valid and not Ready and not Rst) -> next Valid;
        -- psl p_data_stable  : assert always (Valid and not Ready and not Rst) -> next stable(Data);

    end generate;

    g_output_rst : if not IsInput_g and ValidLowAfterReset_g generate

        -- Valid deasserted after reset
        -- psl p_valid_rst : assert always Rst -> next (not Valid);

    end generate;

    -- vsg_on comment_010

end architecture;
