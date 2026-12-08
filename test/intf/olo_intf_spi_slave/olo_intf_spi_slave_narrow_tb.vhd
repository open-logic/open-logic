---------------------------------------------------------------------------------------------------
-- Copyright (c) 2026 by Oliver Bruendler, Switzerland
-- Authors: Oliver Bruendler
---------------------------------------------------------------------------------------------------

---------------------------------------------------------------------------------------------------
-- Description
---------------------------------------------------------------------------------------------------
-- Testbench for olo_intf_spi_slave with the smallest supported TransWidth_g. The olo_intf_spi_master
-- is used as SPI master because olo_intf_spi_slave_tb only supports TransWidth_g >= 8.

---------------------------------------------------------------------------------------------------
-- Libraries
---------------------------------------------------------------------------------------------------
library ieee;
    use ieee.std_logic_1164.all;
    use ieee.numeric_std.all;

library vunit_lib;
    context vunit_lib.vunit_context;

library olo;
    use olo.olo_base_pkg_math.all;

---------------------------------------------------------------------------------------------------
-- Entity
---------------------------------------------------------------------------------------------------
-- vunit: run_all_in_same_sim
entity olo_intf_spi_slave_narrow_tb is
    generic (
        TransWidth_g : positive range 2 to 4 := 2;
        SpiCpol_g    : natural range 0 to 1  := 0;
        SpiCpha_g    : natural range 0 to 1  := 0;
        LsbFirst_g   : boolean               := false;
        runner_cfg   : string
    );
end entity;

architecture sim of olo_intf_spi_slave_narrow_tb is

    -----------------------------------------------------------------------------------------------
    -- Constants
    -----------------------------------------------------------------------------------------------
    constant ClkFrequency_c : real := 100.0e6;
    constant BusFrequency_c : real := 5.0e6;
    constant ClkPeriod_c    : time := (1 sec) / ClkFrequency_c;

    -----------------------------------------------------------------------------------------------
    -- Interface Signals
    -----------------------------------------------------------------------------------------------
    signal Clk : std_logic := '0';
    signal Rst : std_logic := '1';

    -- Master
    signal Cmd_Valid     : std_logic                                   := '0';
    signal Cmd_Ready     : std_logic;
    signal Cmd_Data      : std_logic_vector(TransWidth_g - 1 downto 0) := (others => '0');
    signal MstResp_Valid : std_logic;
    signal MstResp_Data  : std_logic_vector(TransWidth_g - 1 downto 0);

    -- SPI
    signal Spi_Sclk : std_logic;
    signal Spi_Mosi : std_logic;
    signal Spi_Miso : std_logic;
    signal Spi_Cs_n : std_logic_vector(0 downto 0);

    -- Slave
    signal Rx_Valid      : std_logic;
    signal Rx_Data       : std_logic_vector(TransWidth_g - 1 downto 0);
    signal Tx_Data       : std_logic_vector(TransWidth_g - 1 downto 0) := (others => '0');
    signal Resp_Valid    : std_logic;
    signal Resp_Sent     : std_logic;
    signal Resp_Aborted  : std_logic;
    signal Resp_CleanEnd : std_logic;

    -- Monitoring
    signal RxCnt       : natural                                     := 0;
    signal RxLast      : std_logic_vector(TransWidth_g - 1 downto 0) := (others => '0');
    signal SentCnt     : natural                                     := 0;
    signal AbortedCnt  : natural                                     := 0;
    signal CleanEndCnt : natural                                     := 0;

begin

    -----------------------------------------------------------------------------------------------
    -- TB Control
    -----------------------------------------------------------------------------------------------
    test_runner_watchdog(runner, 1 ms);

    p_control : process is
        variable Mosi_v : std_logic_vector(TransWidth_g - 1 downto 0);
        variable Miso_v : std_logic_vector(TransWidth_g - 1 downto 0);
    begin
        test_runner_setup(runner, runner_cfg);

        while test_suite loop

            -- Reset
            wait until rising_edge(Clk);
            Rst <= '1';
            wait for 1 us;
            wait until rising_edge(Clk);
            Rst <= '0';
            wait until rising_edge(Clk);

            -- Transactions in both directions (all values, MISO is the inverted MOSI value)
            if run("NarrowTransactions") then

                for i in 0 to 2**TransWidth_g - 1 loop
                    Mosi_v   := toUslv(i, TransWidth_g);
                    Miso_v   := not Mosi_v;
                    Tx_Data  <= Miso_v;
                    Cmd_Data <= Mosi_v;

                    -- Execute transaction
                    Cmd_Valid <= '1';
                    wait until rising_edge(Clk) and Cmd_Ready = '1';
                    Cmd_Valid <= '0';
                    wait until rising_edge(Clk) and MstResp_Valid = '1';

                    -- Check data in both directions
                    check_equal(MstResp_Data, Miso_v, "MISO data wrong in transaction " & integer'image(i));
                    check_equal(RxCnt, i + 1, "Rx_Valid count wrong in transaction " & integer'image(i));
                    check_equal(RxLast, Mosi_v, "MOSI data wrong in transaction " & integer'image(i));

                    -- Wait for CS high (CleanEnd)
                    wait for 1 us;
                end loop;

                -- Check responses
                check_equal(SentCnt, 2**TransWidth_g, "Resp_Sent count wrong");
                check_equal(CleanEndCnt, 2**TransWidth_g, "Resp_CleanEnd count wrong");
                check_equal(AbortedCnt, 0, "Resp_Aborted count wrong");

            end if;

        end loop;

        -- TB done
        test_runner_cleanup(runner);
    end process;

    -----------------------------------------------------------------------------------------------
    -- Clock
    -----------------------------------------------------------------------------------------------
    Clk <= not Clk after 0.5 * ClkPeriod_c;

    -----------------------------------------------------------------------------------------------
    -- Monitoring
    -----------------------------------------------------------------------------------------------
    p_monitor : process (Clk) is
    begin
        if rising_edge(Clk) then
            if Rx_Valid = '1' then
                RxCnt  <= RxCnt + 1;
                RxLast <= Rx_Data;
            end if;
            if Resp_Valid = '1' then
                if Resp_Sent = '1' then
                    SentCnt <= SentCnt + 1;
                end if;
                if Resp_Aborted = '1' then
                    AbortedCnt <= AbortedCnt + 1;
                end if;
                if Resp_CleanEnd = '1' then
                    CleanEndCnt <= CleanEndCnt + 1;
                end if;
            end if;
        end if;
    end process;

    -----------------------------------------------------------------------------------------------
    -- DUT
    -----------------------------------------------------------------------------------------------
    i_dut : entity olo.olo_intf_spi_slave
        generic map (
            TransWidth_g => TransWidth_g,
            SpiCpol_g    => SpiCpol_g,
            SpiCpha_g    => SpiCpha_g,
            LsbFirst_g   => LsbFirst_g
        )
        port map (
            Clk           => Clk,
            Rst           => Rst,
            Rx_Valid      => Rx_Valid,
            Rx_Data       => Rx_Data,
            Tx_Data       => Tx_Data,
            Resp_Valid    => Resp_Valid,
            Resp_Sent     => Resp_Sent,
            Resp_Aborted  => Resp_Aborted,
            Resp_CleanEnd => Resp_CleanEnd,
            Spi_Sclk      => Spi_Sclk,
            Spi_Mosi      => Spi_Mosi,
            Spi_Cs_n      => Spi_Cs_n(0),
            Spi_Miso      => Spi_Miso
        );

    -----------------------------------------------------------------------------------------------
    -- SPI Master
    -----------------------------------------------------------------------------------------------
    i_master : entity olo.olo_intf_spi_master
        generic map (
            ClkFreq_g       => ClkFrequency_c,
            SclkFreq_g      => BusFrequency_c,
            MaxTransWidth_g => TransWidth_g,
            CsHighTime_g    => 100.0e-9,
            SpiCpol_g       => SpiCpol_g,
            SpiCpha_g       => SpiCpha_g,
            SlaveCnt_g      => 1,
            LsbFirst_g      => LsbFirst_g
        )
        port map (
            Clk        => Clk,
            Rst        => Rst,
            Cmd_Valid  => Cmd_Valid,
            Cmd_Ready  => Cmd_Ready,
            Cmd_Data   => Cmd_Data,
            Resp_Valid => MstResp_Valid,
            Resp_Data  => MstResp_Data,
            Spi_Sclk   => Spi_Sclk,
            Spi_Mosi   => Spi_Mosi,
            Spi_Miso   => Spi_Miso,
            Spi_Cs_n   => Spi_Cs_n
        );

end architecture;
