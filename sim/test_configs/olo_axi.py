# ---------------------------------------------------------------------------------------------------
# Copyright (c) 2025 by Oliver Bründler
# Authors: Oliver Bruendler
# ---------------------------------------------------------------------------------------------------

# ---------------------------------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------------------------------
from .utils import named_config

# ---------------------------------------------------------------------------------------------------
# Functionality
# ---------------------------------------------------------------------------------------------------

def add_configs(olo_tb):
    """
    Add all axi testbench configurations to the VUnit Library
    :param olo_tb: Testbench library
    """
    ### olo_axi_lite_slave ###
    axi_lite_slave_tb = 'olo_axi_lite_slave_tb'
    tb = olo_tb.test_bench(axi_lite_slave_tb)
    for AxiAddrWidth in [8, 12, 16, 32]:
        for AxiDataWidth in [8, 16, 32, 128]:
            named_config(tb, {'AxiAddrWidth_g': AxiAddrWidth, 'AxiDataWidth_g': AxiDataWidth})

    ### olo_axi_master_simple ###
    axi_master_simple_tb = 'olo_axi_master_simple_tb'
    tb = olo_tb.test_bench(axi_master_simple_tb)
    for ImplRead in [True, False]:
        for ImplWrite in [True, False]:
            #Skip illegal case where no functionality is implemented
            if (not ImplRead) and (not ImplWrite): continue
            for AddrWidth in [16, 20, 32]:
                named_config(tb, {'ImplRead_g': ImplRead, 'ImplWrite_g': ImplWrite, 'AxiAddrWidth_g': AddrWidth})
            for DataWidth in [16, 32, 64]:
                named_config(tb, {'ImplRead_g': ImplRead, 'ImplWrite_g': ImplWrite, 'AxiDataWidth_g': DataWidth})
    #Case reported by customer
    named_config(tb, {'ImplRead_g': True, 'ImplWrite_g': True, 'AxiAddrWidth_g': 12, 'AxiDataWidth_g': 8, 'AxiMaxOpenTransactions_g': 1})
    #Transactions split at AxiMaxBeats_g with fewer beats than bytes per beat (smallest AxiMaxBeats_g, largest below)
    for DataWidth, MaxBeats in [(32, 1), (64, 7)]:
        named_config(tb, {'ImplRead_g': True, 'ImplWrite_g': True, 'AxiDataWidth_g': DataWidth, 'AxiMaxBeats_g': MaxBeats})
    #More beats than a 4 KB boundary allows (largest AxiMaxBeats_g, up to the largest AxiDataWidth_g)
    for DataWidth, MaxBeats in [(512, 256), (1024, 256)]:
        named_config(tb, {'ImplRead_g': True, 'ImplWrite_g': True, 'AxiDataWidth_g': DataWidth, 'AxiMaxBeats_g': MaxBeats})
    #Fewer command size bits than the beat counter
    named_config(tb, {'ImplRead_g': True, 'ImplWrite_g': True, 'AxiMaxBeats_g': 256, 'UserTransactionSizeBits_g': 6})

    # Size zero tests (intentionally trigger the simulation error of the DUT, hence do not stop on errors)
    for ImplRead, ImplWrite in [(True, True), (True, False), (False, True)]:
        tb.add_config(name=f'SizeZeroTests-ImplRead_g={ImplRead}-ImplWrite_g={ImplWrite}',
                      generics={'ImplRead_g': ImplRead, 'ImplWrite_g': ImplWrite, 'SizeZeroTests_g': True},
                      sim_options={'vhdl_assert_stop_level': 'failure'})

    ### olo_axi_master_full ###
    axi_master_full_tb = 'olo_axi_master_full_tb'
    tb = olo_tb.test_bench(axi_master_full_tb)
    #Check Widths
    for AddrWidth in [16, 20, 32]:
        named_config(tb, {'ImplRead_g': True, 'ImplWrite_g': True, 'AxiAddrWidth_g': AddrWidth})
    for DataWidth in [16, 32, 64]:
        for UserWidth in [8, 16, 32, 64]:
            if UserWidth > DataWidth: continue #Skip illegal configurations
            named_config(tb, {'ImplRead_g': True, 'ImplWrite_g': True,
                                'AxiDataWidth_g': DataWidth, 'UserDataWidth_g': UserWidth})
    #Check 8-bit AXI data and the narrowest address widths for the size width (default size width at 26 bits)
    named_config(tb, {'ImplRead_g': True, 'ImplWrite_g': True, 'AxiDataWidth_g': 8, 'UserDataWidth_g': 8})
    named_config(tb, {'ImplRead_g': True, 'ImplWrite_g': True, 'AxiAddrWidth_g': 12})
    named_config(tb, {'ImplRead_g': True, 'ImplWrite_g': True, 'AxiAddrWidth_g': 26, 'UserTransactionSizeBits_g': 24})
    #Check Partial Implementations
    for ImplRead in [True, False]:
        for ImplWrite in [True, False]:
            named_config(tb, {'ImplRead_g': ImplRead, 'ImplWrite_g': ImplWrite})

            #Skip illegal case where no functionality is implemented
            if (not ImplRead) and (not ImplWrite): continue
    #Transactions split at AxiMaxBeats_g with fewer beats than bytes per beat
    named_config(tb, {'ImplRead_g': True, 'ImplWrite_g': True, 'AxiDataWidth_g': 64, 'AxiMaxBeats_g': 7})
    # Size zero tests (intentionally trigger the simulation error of the DUT, hence do not stop on errors)
    for ImplRead, ImplWrite in [(True, True), (True, False), (False, True)]:
        tb.add_config(name=f'SizeZeroTests-ImplRead_g={ImplRead}-ImplWrite_g={ImplWrite}',
                      generics={'ImplRead_g': ImplRead, 'ImplWrite_g': ImplWrite, 'SizeZeroTests_g': True},
                      sim_options={'vhdl_assert_stop_level': 'failure'})

    ### olo_axi_pl_stage ###
    axi_pl_stage_tb = 'olo_axi_pl_stage_tb'
    tb = olo_tb.test_bench(axi_pl_stage_tb)
    for AddrWidth in [32, 64]:
        named_config(tb, {'AddrWidth_g': AddrWidth})
    for DataWidth in [16, 64]:
        named_config(tb, {'DataWidth_g': DataWidth})
    for IdWidth in [0, 4]:
        named_config(tb, {'IdWidth_g': IdWidth})
    for UserWidth in [0, 4, 16]:
        named_config(tb, {'UserWidth_g': UserWidth})
    for Stages in [1, 4, 12]:
        named_config(tb, {'Stages_g': Stages})