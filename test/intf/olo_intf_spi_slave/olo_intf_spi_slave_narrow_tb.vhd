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
    context vunit_lib.com_context;
    context vunit_lib.vc_context;

library olo;
    use olo.olo_base_pkg_math.all;
    use olo.olo_base_pkg_logic.all;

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

    -- VUnit AXI4-Stream VCs compare TDATA byte-wise (based on TKEEP), so for data narrower than
    -- 8 bits TDATA is not checked at all. The VCs are therefore operated on zero-padded 8-bit data.
    constant VcWidth_c : positive := 8;

    function toVc (Data : std_logic_vector) return std_logic_vector is
    begin
        return zerosVector(VcWidth_c - Data'length) & Data;
    end function;

    -- Slave response flags (Sent & Aborted & CleanEnd)
    constant RespSent_c     : std_logic_vector(VcWidth_c - 1 downto 0) := toVc("100");
    constant RespCleanEnd_c : std_logic_vector(VcWidth_c - 1 downto 0) := toVc("001");

    -----------------------------------------------------------------------------------------------
    -- Verification Components
    -----------------------------------------------------------------------------------------------
    -- SPI master command (MOSI data) and response (MISO data)
    constant CmdMaster_c    : axi_stream_master_t := new_axi_stream_master (
        data_length => VcWidth_c
    );
    constant MstRespSlave_c : axi_stream_slave_t  := new_axi_stream_slave (
        data_length => VcWidth_c
    );

    -- SPI slave TX data (MISO), RX data (MOSI) and response flags
    constant TxMaster_c  : axi_stream_master_t := new_axi_stream_master (
        data_length => VcWidth_c
    );
    constant RxSlave_c   : axi_stream_slave_t  := new_axi_stream_slave (
        data_length => VcWidth_c
    );
    constant RespSlave_c : axi_stream_slave_t  := new_axi_stream_slave (
        data_length => VcWidth_c
    );

    -----------------------------------------------------------------------------------------------
    -- Interface Signals
    -----------------------------------------------------------------------------------------------
    signal Clk : std_logic := '0';
    signal Rst : std_logic := '1';

    -- Master
    signal Cmd_Valid     : std_logic;
    signal Cmd_Ready     : std_logic;
    signal Cmd_Data      : std_logic_vector(TransWidth_g - 1 downto 0);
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
    signal Tx_Valid      : std_logic;
    signal Tx_Ready      : std_logic;
    signal Tx_Data       : std_logic_vector(TransWidth_g - 1 downto 0);
    signal Resp_Valid    : std_logic;
    signal Resp_Sent     : std_logic;
    signal Resp_Aborted  : std_logic;
    signal Resp_CleanEnd : std_logic;

    -- Verification components (zero-padded data)
    signal CmdVc_Data     : std_logic_vector(VcWidth_c - 1 downto 0);
    signal MstRespVc_Data : std_logic_vector(VcWidth_c - 1 downto 0);
    signal TxVc_Data      : std_logic_vector(VcWidth_c - 1 downto 0);
    signal RxVc_Data      : std_logic_vector(VcWidth_c - 1 downto 0);
    signal RespVc_Data    : std_logic_vector(VcWidth_c - 1 downto 0);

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
                    Mosi_v := toUslv(i, TransWidth_g);
                    Miso_v := not Mosi_v;

                    -- Stimuli
                    push_axi_stream(net, TxMaster_c, toVc(Miso_v));
                    push_axi_stream(net, CmdMaster_c, toVc(Mosi_v));

                    -- Expected data in both directions
                    check_axi_stream(
                        net        => net,
                        axi_stream => MstRespSlave_c,
                        expected   => toVc(Miso_v),
                        blocking   => false,
                        msg        => "MISO data wrong in transaction " & integer'image(i));
                    check_axi_stream(
                        net        => net,
                        axi_stream => RxSlave_c,
                        expected   => toVc(Mosi_v),
                        blocking   => false,
                        msg        => "MOSI data wrong in transaction " & integer'image(i));

                    -- Expected slave responses
                    check_axi_stream(
                        net        => net,
                        axi_stream => RespSlave_c,
                        expected   => RespSent_c,
                        blocking   => false,
                        msg        => "Resp_Sent wrong in transaction " & integer'image(i));
                    check_axi_stream(
                        net        => net,
                        axi_stream => RespSlave_c,
                        expected   => RespCleanEnd_c,
                        blocking   => false,
                        msg        => "Resp_CleanEnd wrong in transaction " & integer'image(i));
                end loop;

            end if;

            -- Wait until all transactions are done
            wait_until_idle(net, as_sync(CmdMaster_c));
            wait_until_idle(net, as_sync(TxMaster_c));
            wait_until_idle(net, as_sync(MstRespSlave_c));
            wait_until_idle(net, as_sync(RxSlave_c));
            wait_until_idle(net, as_sync(RespSlave_c));
            wait for 1 us;

        end loop;

        -- TB done
        test_runner_cleanup(runner);
    end process;

    -----------------------------------------------------------------------------------------------
    -- Clock
    -----------------------------------------------------------------------------------------------
    Clk <= not Clk after 0.5 * ClkPeriod_c;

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
            Tx_Valid      => Tx_Valid,
            Tx_Ready      => Tx_Ready,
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

    -----------------------------------------------------------------------------------------------
    -- Verification Components
    -----------------------------------------------------------------------------------------------
    -- Width adaption
    Cmd_Data       <= CmdVc_Data(Cmd_Data'range);
    Tx_Data        <= TxVc_Data(Tx_Data'range);
    MstRespVc_Data <= toVc(MstResp_Data);
    RxVc_Data      <= toVc(Rx_Data);
    RespVc_Data    <= toVc(Resp_Sent & Resp_Aborted & Resp_CleanEnd);

    vc_cmd : entity vunit_lib.axi_stream_master
        generic map (
            Master => CmdMaster_c
        )
        port map (
            AClk   => Clk,
            TValid => Cmd_Valid,
            TReady => Cmd_Ready,
            TData  => CmdVc_Data
        );

    vc_mst_resp : entity vunit_lib.axi_stream_slave
        generic map (
            Slave => MstRespSlave_c
        )
        port map (
            AClk   => Clk,
            TValid => MstResp_Valid,
            TData  => MstRespVc_Data
        );

    vc_tx : entity vunit_lib.axi_stream_master
        generic map (
            Master => TxMaster_c
        )
        port map (
            AClk   => Clk,
            TValid => Tx_Valid,
            TReady => Tx_Ready,
            TData  => TxVc_Data
        );

    vc_rx : entity vunit_lib.axi_stream_slave
        generic map (
            Slave => RxSlave_c
        )
        port map (
            AClk   => Clk,
            TValid => Rx_Valid,
            TData  => RxVc_Data
        );

    vc_resp : entity vunit_lib.axi_stream_slave
        generic map (
            Slave => RespSlave_c
        )
        port map (
            AClk   => Clk,
            TValid => Resp_Valid,
            TData  => RespVc_Data
        );

end architecture;
