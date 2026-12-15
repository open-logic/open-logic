# ---------------------------------------------------------------------------------------------------
# Copyright (c) 2025-2026 by Oliver Bründler
# Authors: Oliver Bruendler
# ---------------------------------------------------------------------------------------------------

# ---------------------------------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------------------------------
from .utils import named_config
import sys
import os
from functools import partial

# Import for fix cosimulations
sys.path.append(os.path.join(os.path.dirname(__file__), '../../test'))
from fix import *

# ---------------------------------------------------------------------------------------------------
# Functionality
# ---------------------------------------------------------------------------------------------------

def add_configs(olo_tb):
    """
    Add all fix testbench configurations to the VUnit Library
    :param olo_tb: Testbench library
    """

    ### VC / olo_fix_sim_stimuli / olo_fix_sim_checker ###
    vc_tbs = {'olo_fix_vc_tb'          : olo_fix_vc.cosim.cosim,
              'olo_fix_sim_stimuli_tb' : olo_fix_sim_stimuli.cosim.cosim,
              'olo_fix_sim_checker_tb' : olo_fix_sim_checker.cosim.cosim}
    for tb_name, cosim in vc_tbs.items():
        tb = olo_tb.test_bench(tb_name)
        for S in ['0', '1']:
            for F in ['0', '61']: #Ensure numbeers > double precision (53 bits)
                named_config(tb, {'Fmt_g': f'({S},15,{F})'}, 
                                pre_config=cosim)
            
    ### olo_fix_abs ###
    tb = olo_tb.test_bench('olo_fix_abs_tb')
    #Test formats and round/sat modes
    default_generics = {
        'AFmt_g': '(1,8,8)',
        'ResultFmt_g': '(0,8,4)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s',
        'OpRegs_g': 1,
        'RoundReg_g': "YES",
        'SatReg_g': "YES"
    }
    cosim = olo_fix_abs.cosim.cosim
    # Different math
    for Round in ['NonSymPos_s', 'Trunc_s']:
        for Sat in ['Sat_s', 'None_s']:
            named_config(tb, default_generics  | {'Round_g': Round, 'Saturate_g': Sat},
                            pre_config=cosim)
    # Different register settings
    for OpRegs in [0, 4]:
        named_config(tb, default_generics | {'OpRegs_g': OpRegs}, pre_config=cosim)
    for RoundReg in ['NO', 'AUTO']:
        named_config(tb, default_generics | {'RoundReg_g': RoundReg}, pre_config=cosim)
    for SatReg in ['NO', 'AUTO']:
        named_config(tb, default_generics | {'SatReg_g': SatReg}, pre_config=cosim)

    ### olo_fix_neg ###
    tb = olo_tb.test_bench('olo_fix_neg_tb')
    #Test formats and round/sat modes
    default_generics = {
        'AFmt_g': '(1,8,8)',
        'ResultFmt_g': '(0,8,4)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s',
        'OpRegs_g': 1,
        'RoundReg_g': "YES",
        'SatReg_g': "YES"
    }
    cosim = olo_fix_neg.cosim.cosim
    # Different math
    for Round in ['NonSymPos_s', 'Trunc_s']:
        for Sat in ['Sat_s', 'None_s']:
            named_config(tb, default_generics  | {'Round_g': Round, 'Saturate_g': Sat},
                            pre_config=cosim)
    # Different register settings
    for OpRegs in [0, 4]:
        named_config(tb, default_generics | {'OpRegs_g': OpRegs}, pre_config=cosim)
    for RoundReg in ['NO', 'AUTO']:
        named_config(tb, default_generics | {'RoundReg_g': RoundReg}, pre_config=cosim)
    for SatReg in ['NO', 'AUTO']:
        named_config(tb, default_generics | {'SatReg_g': SatReg}, pre_config=cosim)
        
    ### olo_fix_resize ###
    tb = olo_tb.test_bench('olo_fix_resize_tb')
    #Test formats and round/sat modes
    default_generics = {
        'AFmt_g': '(1,8,8)',
        'ResultFmt_g': '(0,4,4)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s',
        'RoundReg_g': "YES",
        'SatReg_g': "YES"
    }
    cosim = olo_fix_resize.cosim.cosim
    # Different math
    for Round in ['NonSymPos_s', 'Trunc_s']:
        for Sat in ['Sat_s', 'None_s']:
            named_config(tb, default_generics  | {'Round_g': Round, 'Saturate_g': Sat},
                            pre_config=cosim)
    # Different register settings
    for RoundReg in ['NO', 'AUTO']:
        named_config(tb, default_generics | {'RoundReg_g': RoundReg}, pre_config=cosim)
    for SatReg in ['NO', 'AUTO']:
        named_config(tb, default_generics | {'SatReg_g': SatReg}, pre_config=cosim)

    ### olo_fix_round ###
    tb = olo_tb.test_bench('olo_fix_round_tb')
    #Test formats and round/sat modes
    default_generics = {
        'AFmt_g': '(1,8,8)',
        'ResultFmt_g': '(1,9,4)',
        'Round_g': 'NonSymPos_s',
        'RoundReg_g': "YES"
    }
    cosim = olo_fix_round.cosim.cosim
    # Different rounding modes
    for Round in ['NonSymPos_s', 'Trunc_s']:
        #For truncation, no additional bit is needed
        override_generics = {'Round_g': Round}
        if Round == 'Trunc_s': 
            override_generics['ResultFmt_g'] = '(1,8,4)'
        named_config(tb, default_generics  | override_generics,
                    pre_config=cosim)
    # Different register settings
    for RoundReg in ['NO', 'AUTO']:
        named_config(tb, default_generics | {'RoundReg_g': RoundReg}, pre_config=cosim)

    ### olo_fix_saturate ###
    tb = olo_tb.test_bench('olo_fix_saturate_tb')
    #Test formats and round/sat modes
    default_generics = {
        'AFmt_g': '(1,8,8)',
        'ResultFmt_g': '(1,4,8)',
        'Saturate_g': 'Sat_s',
        'SatReg_g': "YES"
    }
    cosim = olo_fix_saturate.cosim.cosim
    # Different daturation modes
    for Sat in ['Sat_s', 'None_s']:
        named_config(tb, default_generics  | {'Saturate_g': Sat},
                    pre_config=cosim)
    # Test sign removal
    named_config(tb, default_generics  | {'AFmt_g': '(1,8,8)', 'ResultFmt_g': '(0,4,8)'},
                pre_config=cosim)
    # Test sign adding
    named_config(tb, default_generics  | {'AFmt_g': '(0,8,8)', 'ResultFmt_g': '(1,4,8)'},
                pre_config=cosim)
    # Different register settings
    for SatReg in ['NO', 'AUTO']:
        named_config(tb, default_generics | {'SatReg_g': SatReg}, pre_config=cosim)

    ### olo_fix_add / sub / mult / addsub ###
    fix_addsubb_tbs = {'olo_fix_add_tb' : olo_fix_add.cosim.cosim, 
                       'olo_fix_sub_tb' : olo_fix_sub.cosim.cosim,
                       'olo_fix_mult_tb' : olo_fix_mult.cosim.cosim,
                       'olo_fix_addsub_tb' : olo_fix_addsub.cosim.cosim}
    for tb_name, cosim in fix_addsubb_tbs.items():
        tb = olo_tb.test_bench(tb_name)
        #Test formats and round/sat modes
        default_generics = {
            'AFmt_g': '(1,8,4)',
            'BFmt_g': '(1,5,7)',
            'ResultFmt_g': '(0,6,3)',
            'Round_g': 'NonSymPos_s',
            'Saturate_g': 'Sat_s',
            'OpRegs_g': 1,
            'RoundReg_g': "YES",
            'SatReg_g': "YES"
        }
        # Different rounding
        for Round in ['NonSymPos_s', 'Trunc_s']:
            for Sat in ['Sat_s', 'None_s']:
                named_config(tb, default_generics  | {'Round_g': Round, 'Saturate_g': Sat},
                                pre_config=cosim)
        #Different formats
        for AFmt in ['(0,8,4)', '(1,3,12)']:
            for BFmt in ['(0,5,7)', '(1,3,15)']:
                named_config(tb, default_generics  | {'AFmt_g': AFmt, 'BFmt_g': BFmt},
                                pre_config=cosim)
        # Different register settings
        for OpRegs in [0, 4]:
            named_config(tb, default_generics | {'OpRegs_g': OpRegs}, pre_config=cosim)
        for RoundReg in ['NO', 'AUTO']:
            named_config(tb, default_generics | {'RoundReg_g': RoundReg}, pre_config=cosim)
        for SatReg in ['NO', 'AUTO']:
            named_config(tb, default_generics | {'SatReg_g': SatReg}, pre_config=cosim)

    ### olo_fix_compare ###
    tb = olo_tb.test_bench('olo_fix_compare_tb')
    #Test formats and round/sat modes
    default_generics = {
        'AFmt_g': '(1,8,8)',
        'BFmt_g': '(1,4,3)',
        'Comparison_g': '=',
        'OpRegs_g': 1
    }
    cosim = olo_fix_compare.cosim.cosim
    # Comparison modes
    for Comparison in ['=', '!=', '<', '<=', '>', '>=']:
        named_config(tb, default_generics  | {'Comparison_g': Comparison},
                        pre_config=cosim)
    # Different register settings
    for OpRegs in [0, 4]:
        named_config(tb, default_generics | {'OpRegs_g': OpRegs}, pre_config=cosim)

    ### olo_fix_from_real ###
    tb = olo_tb.test_bench('olo_fix_from_real_tb')
    #Test formats and round/sat modes
    for Format in ['(1,4,4)', '(0,4,4)', '(0,4,0)', '(0,0,4)']:
        for Value in ['1.0', '1.33', '0.5', '-0.25', '0.125']:
            named_config(tb, {'ResultFmt_g': Format, 'Value_g': Value})

    ### olo_fix_to_real ###
    tb = olo_tb.test_bench('olo_fix_to_real_tb')
    #Test formats and round/sat modes
    for Format in ['(1,4,4)', '(0,4,4)', '(0,4,0)', '(0,0,4)']:
        for Value in ['1.0', '1.33', '0.5', '-0.25', '0.125']:
            named_config(tb, {'AFmt_g': Format, 'Value_g': Value})

    ### olo_fix_pkg ###
    tb = olo_tb.test_bench('olo_fix_pkg_tb')
    cosim = olo_fix_pkg.cosim.cosim
    tb.add_config(name="default", pre_config=partial(cosim, generics={}))

    ### olo_fix_limit ###
    tb = olo_tb.test_bench('olo_fix_limit_tb')
    #Test formats and round/sat modes
    default_generics = {
        'InFmt_g': '(1,8,8)',
        'LimLoFmt_g': '(1,8,8)',
        'LimHiFmt_g': '(0,8,8)',
        'ResultFmt_g': '(1,8,8)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s',
        'UseFixedLimits_g': False,
        'FixedLimLo_g': '0.0',
        'FixedLimHi_g': '0.0'
    }
    cosim = olo_fix_limit.cosim.cosim
    # default
    named_config(tb, default_generics, pre_config=cosim, short_name='default')
    # Fixed limits
    fix_generics = default_generics.copy()
    fix_generics.pop('LimLoFmt_g', None)
    fix_generics.pop('LimHiFmt_g', None)
    named_config(tb, fix_generics | {'UseFixedLimits_g': 'True', 'FixedLimLo_g': '-3.25', 'FixedLimHi_g': '5.0'},
                 pre_config=cosim, short_name='fixed_limits')
    # Different formats
    for LimLoFmt in ['(1,8,4)', '(1,3,12)']:
        for LimHiFmt in ['(0,8,4)', '(1,3,12)']:
            named_config(tb, default_generics  | {'LimLoFmt_g': LimLoFmt, 'LimHiFmt_g': LimHiFmt},
                         pre_config=cosim, short_name=f'diff-formats-Lo={LimLoFmt}-Hi={LimHiFmt}')
    # Different register settings
    for RoundReg in ['NO', 'AUTO']:
        for SatReg in ['NO', 'AUTO']:
            named_config(tb, default_generics | {'RoundReg_g': RoundReg, 'SatReg_g': SatReg},
                         pre_config=cosim, short_name=f'diff-regs-RoundReg={RoundReg}-SatReg={SatReg}')

    ### olo_fix_cordic_rot ###
    tb = olo_tb.test_bench('olo_fix_cordic_rot_tb')
    #Test formats and round/sat modes
    default_generics = {
        'InMagFmt_g': '(0, 0, 16)',
        'InAngFmt_g': '(0, 0, 15)',
        'OutFmt_g': '(1, 2, 16)',
        'IntXyFmt_g': '(1, 2, 22)',
        'IntAngFmt_g': '(1, -2, 23)',
        'Iterations_g': '21',
        'GainCorrCoefFmt_g': '(0, 0, 17)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s',
        'Mode_g' : 'PIPELINED'
    }
    cosim = olo_fix_cordic_rot.cosim.cosim

    #Execute all simulations pipelined and non-pipelined
    for Mode in ['PIPELINED', 'SERIAL']:
        # General Check
        generics = default_generics.copy()
        generics['Mode_g'] = Mode
        named_config(tb, generics, pre_config=cosim, short_name=f'default-General-Mode_g={Mode}')

        # Check Auto Formats
        generics = default_generics.copy()
        generics['Mode_g'] = Mode
        generics['IntXyFmt_g'] = 'AUTO'
        generics['IntAngFmt_g'] = 'AUTO'
        named_config(tb, generics, pre_config=cosim, short_name=f'default-AutoFmt-Mode_g={Mode}')

        # Check no round/sat
        generics = default_generics.copy()
        generics['Mode_g'] = Mode
        generics['Round_g'] = 'Trunc_s'
        generics['Saturate_g'] = 'None_s'
        named_config(tb, generics, pre_config=cosim, short_name=f'default-NoRoundSat-Mode_g={Mode}')   

        # Check no Correction
        generics = default_generics.copy()
        generics['Mode_g'] = Mode
        generics['GainCorrCoefFmt_g'] = 'NONE'
        named_config(tb, generics, pre_config=cosim, short_name=f'default-NoGc-Mode_g={Mode}') 

        # CheckLow Resolution
        generics = default_generics.copy()
        generics['Mode_g'] = Mode
        generics['IntXyFmt_g'] = '(1,0,8)'
        generics['IntAngFmt_g'] = '(1,-2,8)'
        generics['Iterations_g'] = '5'
        generics['OutFmt_g'] = '(1,0,8)'
        named_config(tb, generics, pre_config=cosim, short_name=f'default-LowRes-Mode_g={Mode}')   

    ### olo_fix_cordic_vect ###
    tb = olo_tb.test_bench('olo_fix_cordic_vect_tb')
    #Test formats and round/sat modes
    default_generics = {
        'InFmt_g': '(1, 0, 16)',
        'OutAngFmt_g': '(0, 0, 15)',
        'OutMagFmt_g': '(0, 0, 16)',
        'IntXyFmt_g': '(1, 2, 22)',
        'IntAngFmt_g': '(1, -1, 23)',
        'Iterations_g': '21',
        'GainCorrCoefFmt_g': '(0, 0, 17)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s',
        'Mode_g' : 'PIPELINED'
    }
    cosim = olo_fix_cordic_vect.cosim.cosim

    #Execute all simulations pipelined and non-pipelined
    for Mode in ['PIPELINED', 'SERIAL']:
        # General Check
        generics = default_generics.copy()
        generics['Mode_g'] = Mode
        named_config(tb, generics, pre_config=cosim, short_name=f'default-General-Mode_g={Mode}')

        # Check Auto Formats
        generics = default_generics.copy()
        generics['Mode_g'] = Mode
        generics['IntXyFmt_g'] = 'AUTO'
        generics['IntAngFmt_g'] = 'AUTO'
        named_config(tb, generics, pre_config=cosim, short_name=f'default-AutoFmt-Mode_g={Mode}')

        # Check no round/sat
        generics = default_generics.copy()
        generics['Mode_g'] = Mode
        generics['Round_g'] = 'Trunc_s'
        generics['Saturate_g'] = 'None_s'
        named_config(tb, generics, pre_config=cosim, short_name=f'default-NoRoundSat-Mode_g={Mode}')   

        # Check no Correction
        generics = default_generics.copy()
        generics['Mode_g'] = Mode
        generics['GainCorrCoefFmt_g'] = 'NONE'
        named_config(tb, generics, pre_config=cosim, short_name=f'default-NoGc-Mode_g={Mode}') 

        # CheckLow Resolution
        generics = default_generics.copy()
        generics['Mode_g'] = Mode
        generics['IntXyFmt_g'] = '(1,0,8)'
        generics['IntAngFmt_g'] = '(1,-1,8)'
        generics['Iterations_g'] = '5'
        generics['OutMagFmt_g'] = '(0,0,8)'
        generics['OutAngFmt_g'] = '(0,0,8)'
        named_config(tb, generics, pre_config=cosim, short_name=f'default-LowRes-Mode_g={Mode}')

    ### olo_fix_bin_div ###
    tb = olo_tb.test_bench('olo_fix_bin_div_tb')    
    #Test formats and round/sat modes
    default_generics = {
        'NumFmt_g': '(0, 2, 10)',
        'DenomFmt_g': '(1, 3, 4)',
        'OutFmt_g': '(1, 8, 12)',
        'Mode_g' : 'SERIAL',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }
    cosim = olo_fix_bin_div.cosim.cosim

    for Mode in ['SERIAL', 'PIPELINED']:

        default_generics['Mode_g'] = Mode

        # General
        named_config(tb, default_generics, pre_config=cosim, short_name=f'default-{Mode}')

        # Signed/Unsigned commbinations
        for num_name, num_fmt in {"Signed": '(1,2,10)', "Unsigned": '(0,2,10)'}.items():
            for denom_name, denom_fmt in {"Signed": '(1,3,4)', "Unsigned": '(0,3,4)'}.items():
                named_config(tb, default_generics  | {'NumFmt_g': num_fmt, 'DenomFmt_g': denom_fmt},
                                pre_config=cosim,
                                short_name=f'{Mode}-SignCheck-NumFmt_g={num_name}-DenomFmt_g={denom_name}')
                
        # Test unsigned output
        named_config(tb, default_generics  | {'OutFmt_g': '(0,8,12)'},
                        pre_config=cosim,
                        short_name=f'{Mode}-UnsignedOutput')
                
        # Test no rounding
        named_config(tb, default_generics  | {'Round_g': 'Trunc_s'},
                        pre_config=cosim,
                        short_name=f'{Mode}-NoRounding')
        
        # Test no saturation
        named_config(tb, default_generics  | {'Saturate_g': 'None_s'},
                        pre_config=cosim,
                        short_name=f'{Mode}-NoSaturation')

        # Test saturation with numerator much wider than output (quotient far out of range)
        named_config(tb, default_generics  | {'NumFmt_g': '(1,8,0)', 'DenomFmt_g': '(1,2,4)', 'OutFmt_g': '(1,1,6)'},
                        pre_config=cosim,
                        short_name=f'{Mode}-OverflowWideNum')


    ### olo_fix_cic_dec_tdm ###
    tb = olo_tb.test_bench('olo_fix_cic_dec_tdm_tb')    
    #Test formats and round/sat modes
    default_generics = {
        'Channels_g': '1',
        'Order_g': '3',
        'Ratio_g': '4',
        'FixedRatio_g': 'False',
        'DiffDelay_g': '1',
        'InFmt_g': '(1, 0, 11)',
        'OutFmt_g': '(1, 0, 15)',
        'GainCorrCoefFmt_g': '(0, 1, 16)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }
    cosim = olo_fix_cic_dec_tdm.cosim.cosim

    for Channels in ['1', '4']:
        for FixedRatio in ['False', 'True']:
            # Default
            named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'FixedRatio_g': f'{FixedRatio}'},
                            pre_config=cosim,
                            short_name=f'CH{Channels}-FixedRatio={FixedRatio}-Default')           

            #Gain Correction off
            named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'FixedRatio_g': f'{FixedRatio}', 'GainCorrCoefFmt_g': 'NONE'},
                            pre_config=cosim,
                            short_name=f'CH{Channels}-FixedRatio={FixedRatio}-NoGc')
            # Different Ratios & Orders
            named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'FixedRatio_g': f'{FixedRatio}', 'Order_g': '6', 'Ratio_g': '3'},
                            pre_config=cosim,
                            short_name=f'CH{Channels}-FixedRatio={FixedRatio}-Order=6-Ratio=3')                 

            # Different Diff Delay
            named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'FixedRatio_g': f'{FixedRatio}', 'DiffDelay_g': '2'},
                            pre_config=cosim,
                            short_name=f'CH{Channels}-FixedRatio={FixedRatio}-DiffDelay=2')

    # Overflow
    named_config(tb, default_generics  | {'Round_g': 'Trunc_s', 'Saturate_g': 'None_s', 'OutFmt_g': '(1, -2, 15)'},
                    pre_config=cosim,
                    short_name=f'Overflow')      

    # Shorter formasts
    named_config(tb, default_generics  | {'InFmt_g': '(0,0,8)', 'OutFmt_g': '(0,0,8)'},
                    pre_config=cosim,
                    short_name=f'ShortFormats')    

    ### olo_fix_cic_dec_par_tdm ###
    tb = olo_tb.test_bench('olo_fix_cic_dec_par_tdm_tb')    
    #Test formats and round/sat modes
    default_generics = {
        'Channels_g': '1',
        'Order_g': '3',
        'Ratio_g': '4',
        'FixedRatio_g': 'False',
        'DiffDelay_g': '1',
        'InFmt_g': '(1, 0, 11)',
        'OutFmt_g': '(1, 0, 15)',
        'GainCorrCoefFmt_g': '(0, 1, 16)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }
    # The same cosimulation file works for both testbenches.
    cosim = olo_fix_cic_dec_tdm.cosim.cosim

    for Channels in ['1', '3']:
        for FixedRatio in ['False', 'True']:
            # Default
            named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'FixedRatio_g': f'{FixedRatio}'},
                            pre_config=cosim,
                            short_name=f'CH{Channels}-FixedRatio={FixedRatio}-Default')           

            # Different Ratios & Orders
            named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'FixedRatio_g': f'{FixedRatio}', 'Order_g': '6', 'Ratio_g': '5'},
                            pre_config=cosim,
                            short_name=f'CH{Channels}-FixedRatio={FixedRatio}-Order=6-Ratio=3')                 

            # Different Diff Delay
            named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'FixedRatio_g': f'{FixedRatio}', 'DiffDelay_g': '2'},
                            pre_config=cosim,
                            short_name=f'CH{Channels}-FixedRatio={FixedRatio}-DiffDelay=2')

            #Gain Correction off
            named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'FixedRatio_g': f'{FixedRatio}', 'GainCorrCoefFmt_g': 'NONE'},
                            pre_config=cosim,
                            short_name=f'CH{Channels}-FixedRatio={FixedRatio}-NoGc')

    # Overflow
    named_config(tb, default_generics  | {'Round_g': 'Trunc_s', 'Saturate_g': 'None_s', 'OutFmt_g': '(1, -2, 15)'},
                    pre_config=cosim,
                    short_name=f'Overflow')      

    # Shorter formasts
    named_config(tb, default_generics  | {'InFmt_g': '(0,0,8)', 'OutFmt_g': '(0,0,8)'},
                    pre_config=cosim,
                    short_name=f'ShortFormats')    

    ### olo_fix_cic_intp_tdm_par ###
    tb = olo_tb.test_bench('olo_fix_cic_intp_tdm_par_tb')
    #Test formats and round/sat modes
    default_generics = {
        'Channels_g': '1',
        'Order_g': '3',
        'Ratio_g': '4',
        'FixedRatio_g': 'False',
        'DiffDelay_g': '1',
        'InFmt_g': '(1, 0, 11)',
        'OutFmt_g': '(1, 0, 15)',
        'GainCorrCoefFmt_g': '(0, 1, 16)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }
    cosim = olo_fix_cic_intp_tdm_par.cosim.cosim

    for Channels in ['1', '3']:
        # Different Ratios & Orders
        named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'Order_g': '6', 'Ratio_g': '5'},
                        pre_config=cosim,
                        short_name=f'CH{Channels}-Order=6-Ratio=5')

        # Different Diff Delay
        named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'DiffDelay_g': '2'},
                        pre_config=cosim,
                        short_name=f'CH{Channels}-DiffDelay=2')

        # Ratio 1
        named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'Ratio_g': '1', 'FixedRatio_g': 'True'},
                        pre_config=cosim,
                        short_name=f'CH{Channels}-Ratio=1')

        for FixedRatio in ['False', 'True']:
            # Default
            named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'FixedRatio_g': f'{FixedRatio}'},
                            pre_config=cosim,
                            short_name=f'CH{Channels}-FixedRatio={FixedRatio}-Default')

            #Gain Correction off
            named_config(tb, default_generics  | {'Channels_g': f'{Channels}', 'FixedRatio_g': f'{FixedRatio}', 'GainCorrCoefFmt_g': 'NONE'},
                            pre_config=cosim,
                            short_name=f'CH{Channels}-FixedRatio={FixedRatio}-NoGc')

    # Diff delay with multiple running sum taps
    for FixedRatio in ['False', 'True']:
        named_config(tb, default_generics  | {'Channels_g': '3', 'FixedRatio_g': f'{FixedRatio}', 'DiffDelay_g': '3'},
                        pre_config=cosim,
                        short_name=f'CH3-FixedRatio={FixedRatio}-DiffDelay=3')

    # More channels than ratio (In_Ready never deasserted)
    named_config(tb, default_generics  | {'Channels_g': '6', 'Ratio_g': '3'},
                    pre_config=cosim,
                    short_name=f'CH6-Ratio=3')

    # Overflow
    named_config(tb, default_generics  | {'Round_g': 'Trunc_s', 'Saturate_g': 'None_s', 'OutFmt_g': '(1, -2, 15)'},
                    pre_config=cosim,
                    short_name=f'Overflow')

    # Shorter formats (unsigned)
    named_config(tb, default_generics  | {'InFmt_g': '(0,0,8)', 'OutFmt_g': '(0,0,8)'},
                    pre_config=cosim,
                    short_name=f'ShortFormats')

    ### olo_fix_cplx_addsub  ###
    tb = olo_tb.test_bench('olo_fix_cplx_addsub_tb')  

    #Test formats and round/sat modes
    default_generics = {
        'AFmt_g': '(1,8,4)',
        'BFmt_g': '(1,5,7)',
        'ResultFmt_g': '(0,6,3)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s',
        'OpRegs_g': 1,
        'RoundReg_g': "YES",
        'SatReg_g': "YES",
        'IqHandling_g': 'Parallel',
        'Operation_g': 'Sub'
    }
    cosim = olo_fix_cplx_addsub.cosim.cosim

    named_config(tb, default_generics, pre_config=cosim, short_name='default')

    for Operation in ['Add', 'Sub']:
        for IqHandling in ['Parallel', 'TDM']:
            # Different rounding
            for Round in ['NonSymPos_s', 'Trunc_s']:
                for Sat in ['Sat_s', 'None_s']:
                    named_config(tb, default_generics  | {'Round_g': Round, 'Saturate_g': Sat, 
                                                          'IqHandling_g': IqHandling, 'Operation_g': Operation},
                                    pre_config=cosim)

            # Different register settings
            for OpRegs in [0, 4]:
                named_config(tb, default_generics | {'OpRegs_g': OpRegs, 'IqHandling_g': IqHandling, 'Operation_g': Operation}, 
                             pre_config=cosim)
            for RoundReg in ['NO', 'AUTO']:
                named_config(tb, default_generics | {'RoundReg_g': RoundReg, 'IqHandling_g': IqHandling, 'Operation_g': Operation}, 
                             pre_config=cosim)
            for SatReg in ['NO', 'AUTO']:
                named_config(tb, default_generics | {'SatReg_g': SatReg, 'IqHandling_g': IqHandling, 'Operation_g': Operation}, 
                             pre_config=cosim)
                
    ### olo_fix_madd  ###
    tb = olo_tb.test_bench('olo_fix_madd_tb')  

    #Test formats and round/sat modes
    default_generics = {
        'PreAdd_g': False,
        'Operation_g': "Add",
        'MultRegs_g': 1,
        'InBIsCoef_g': False
    }

    named_config(tb, default_generics, short_name='default')

    for Operation in ['Add', 'Sub']:
        for PreAdd in [False, True]:
            for MultRegs in [1, 3]:
                for InBIsCoef in [False, True]:
                    if PreAdd:
                        for PreAddOp in ['Add', 'Sub']:
                            named_config(tb, {'PreAdd_g': PreAdd, 'PreAddOp_g': PreAddOp, 'Operation_g': Operation, 'MultRegs_g': MultRegs, 'InBIsCoef_g': InBIsCoef})
                    else:
                        named_config(tb, {'PreAdd_g': PreAdd, 'Operation_g': Operation, 'MultRegs_g': MultRegs, 'InBIsCoef_g': InBIsCoef, 'ACascade_g': False})
                        named_config(tb, {'PreAdd_g': PreAdd, 'Operation_g': Operation, 'MultRegs_g': MultRegs, 'InBIsCoef_g': InBIsCoef, 'ACascade_g': True})

    ### olo_fix_cplx_mult  ###
    tb = olo_tb.test_bench('olo_fix_cplx_mult_tb')  

    #Test formats and round/sat modes
    default_generics = {
        'Mode_g': "MULT",
        'Implementation_g' : "MULT3",
        'IqHandling_g': 'TDM',
        'AFmt_g': '(1,8,8)',
        'BFmt_g': '(1,8,8)',
        'ResultFmt_g': '(1,9,8)',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s',
        'MultRegs_g': 1
    }
    cosim = olo_fix_cplx_mult.cosim.cosim

    # named_config(tb, default_generics, pre_config=cosim, short_name='default')

    for Mode in ['MULT', 'MIX']:
        for IqHandling in ['Parallel', 'TDM']:
            for Implementation in ['MULT4', 'MULT3']:
                if IqHandling == 'TDM' and Implementation == 'MULT4':
                    # Parallel Iq does not have different mult implementations
                    continue
                overrides = {'Mode_g': Mode, 'IqHandling_g': IqHandling, 'Implementation_g': Implementation}

                # Differnet Mult Regs
                # MultRegs_g=0 is only supported for TDM (Parallel uses olo_fix_madd)
                MultRegsList = [0, 1, 3] if IqHandling == 'TDM' else [1, 3]
                for MultRegs in MultRegsList:
                    overrides['MultRegs_g'] = MultRegs
                    named_config(tb, default_generics | overrides, pre_config=cosim)

                # Different rounding / saturaion
                for Round in ['NonSymNeg_s', 'Trunc_s']:
                    for Sat in ['SatWarn_s', 'None_s']:
                        overrides['Round_g'] = Round
                        overrides['Saturate_g'] = Sat
                        named_config(tb, default_generics | overrides, pre_config=cosim)

    ### olo_fix_sample_hold ###
    tb = olo_tb.test_bench('olo_fix_sample_hold_tb')

    for ResetValid in ['True', 'False']:
            named_config(tb, {'ResetValid_g': ResetValid}) 

    ### olo_fix_mov_avg ###
    tb = olo_tb.test_bench('olo_fix_mov_avg_tb')
    #Test formats and round/sat modes
    default_generics = {
        'InFmt_g': '(1,4,8)',
        'OutFmt_g': '(1,4,8)',
        'Taps_g' : 3,
        'GainCorrCoefFmt_g': '(0,1,16)',
        'GainCorrDataFmt_g': 'AUTO',
        'GainCorrType_g': 'EXACT',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s',
        'RoundReg_g': "YES",
        'SatReg_g': "YES"
    }
    cosim = olo_fix_mov_avg.cosim.cosim

    named_config(tb, default_generics, pre_config=cosim, short_name='default')

    # Different taps
    for Taps in [1, 5]:
        named_config(tb, default_generics | {'Taps_g': Taps}, pre_config=cosim)
    # Different gain correction formats
    named_config(tb, default_generics | {'GainCorrCoefFmt_g': '(0,1,4)'}, pre_config=cosim)
    # Different gain correctio ndata Formats (incl. overflow)
    named_config(tb, default_generics | {'GainCorrDataFmt_g': '(1,0,8)'}, pre_config=cosim)
    # Different gain correction types
    for GainCorrType in ['EXACT', 'SHIFT', 'NONE']:
        # Rounding mode
        for Round in ['NonSymPos_s', 'Trunc_s']:
            for Sat in ['Sat_s', 'None_s']:
                named_config(tb, default_generics  | {'Round_g': Round, 'Saturate_g': Sat, 'GainCorrType_g': GainCorrType},
                             pre_config=cosim)
        # No regs
        SatReg = 'AUTO'
        RoundReg = 'NO'
        named_config(tb, default_generics  | {'Round_g': Round, 'Saturate_g': Sat, 'GainCorrType_g': GainCorrType, 'RoundReg_g': RoundReg, 'SatReg_g': SatReg},
                        pre_config=cosim)
    # Test gain correction through shift for power2 taps
    named_config(tb, default_generics | {'Taps_g': 4, 'GainCorrType_g': 'EXACT'}, pre_config=cosim)
    # Signed input, unsigned output: negative averages must saturate in all gain correction paths
    for GainCorrType in ['EXACT', 'SHIFT', 'NONE']:
        named_config(tb, default_generics | {'Taps_g': 5, 'OutFmt_g': '(0,4,8)', 'GainCorrType_g': GainCorrType},
                     pre_config=cosim, short_name=f'UnsignedOut-GainCorrType={GainCorrType}')
    # Multi-channel (TDM)
    for GainCorrType in ['EXACT', 'SHIFT', 'NONE']:
        named_config(tb, default_generics | {'Channels_g': 3, 'GainCorrType_g': GainCorrType}, pre_config=cosim,
                     short_name=f'CH3-GainCorrType={GainCorrType}')
    named_config(tb, default_generics | {'Channels_g': 3, 'Taps_g': 1}, pre_config=cosim, short_name='CH3-Taps=1')

    ### olo_fix_mix_r2c ###
    tb = olo_tb.test_bench('olo_fix_mix_r2c_tb')
    default_generics = {
        'InFmt_g'   : '(1,8,8)',
        'MixFmt_g'  : '(1,0,15)',
        'OutFmt_g'  : '(1,9,8)',
        'Round_g'   : 'NonSymPos_s',
        'Saturate_g': 'Sat_s',
        'MultRegs_g': 1
    }
    cosim = olo_fix_mix_r2c.cosim.cosim
    
    for MultRegs in [1, 3]:
        named_config(tb, default_generics | {'MultRegs_g': MultRegs}, pre_config=cosim)
    for Round in ['Trunc_s', 'NonSymNeg_s']:
        for Sat in ['None_s', 'SatWarn_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat}, pre_config=cosim)

    ### olo_fix_mix_c2r ###
    tb = olo_tb.test_bench('olo_fix_mix_c2r_tb')
    default_generics = {
        'InFmt_g'      : '(1,8,8)',
        'MixFmt_g'     : '(1,0,15)',
        'OutFmt_g'     : '(1,9,8)',
        'Round_g'      : 'NonSymPos_s',
        'Saturate_g'   : 'Sat_s',
        'MultRegs_g'   : 1,
        'IqHandling_g' : 'Parallel'
    }
    cosim = olo_fix_mix_c2r.cosim.cosim

    for IqHandling in ['Parallel', 'TDM']:
        # MultRegs_g=0 is only supported for TDM (Parallel uses olo_fix_madd)
        MultRegsList = [0, 1, 3] if IqHandling == 'TDM' else [1, 3]
        for MultRegs in MultRegsList:
            named_config(tb, default_generics | {'MultRegs_g': MultRegs, 'IqHandling_g': IqHandling}, pre_config=cosim)
        for Round in ['Trunc_s', 'NonSymNeg_s']:
            for Sat in ['None_s', 'SatWarn_s']:
                named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat, 'IqHandling_g': IqHandling}, pre_config=cosim)

    ### olo_fix_coef_storage ###
    tb = olo_tb.test_bench('olo_fix_coef_storage_tb')

    for StorageType in ['ROM', 'RAM']:
        for Latency in [1, 2]:
            if StorageType == 'RAM':
                for RamReadback in ['True', 'False']:
                    for RamBehavior in ['RBW', 'WBR']:
                         named_config(tb, {'StorageType_g': StorageType, 'RamReadback_g': RamReadback, 'RamBehavior_g': RamBehavior, 'RdLatency_g': Latency})
            else: # ROM
                named_config(tb, {'StorageType_g': StorageType, 'RdLatency_g': Latency})

    ### olo_fix_fir_dec_ser_chtdm ###
    tb = olo_tb.test_bench('olo_fix_fir_dec_ser_chtdm_tb')
    default_generics = {
        'InFmt_g'          : '(1,0,15)',
        'OutFmt_g'         : '(1,-1,17)',
        'CoefFmt_g'        : '(1,0,17)',
        'CoefStorageType_g': 'ROM',
        'CoefRamReadback_g': False,
        'Channels_g'       : 2,
        'Ratio_g'          : 4,
        'Taps_g'           : 16,
        'MultRegs_g'       : 1,
        'RuntimeCfg_g'     : True,
        'Round_g'          : 'NonSymPos_s',
        'Saturate_g'       : 'Sat_s',
        'WriteCoefs_g'     : 'False',
        'GuardBits_g'      : 1
    }
    cosim = olo_fix_fir_dec_ser_chtdm.cosim.cosim

    named_config(tb, default_generics, pre_config=cosim, short_name='default')

    #Different single-settings
    named_config(tb, default_generics | {'Channels_g': 4, 'Ratio_g': 3, 'Taps_g': 5, 'MultRegs_g': 2, 'RuntimeCfg_g': False}, pre_config=cosim, short_name='ch4-r3-taps5-regs2')
    named_config(tb, default_generics | {'Ratio_g': 2}, pre_config=cosim, short_name='ratio2')
    named_config(tb, default_generics | {'Ratio_g': 1}, pre_config=cosim, short_name='ratio1')
    named_config(tb, default_generics | {'Ratio_g': 1, 'RuntimeCfg_g': False}, pre_config=cosim, short_name='ratio1-fixed')

    # Different coef-storage
    named_config(tb, default_generics | {'CoefStorageType_g': 'RAM', 'WriteCoefs_g': True, 'CoefRamReadback_g': True}, pre_config=cosim, short_name='RAM-write')
    named_config(tb, default_generics | {'CoefStorageType_g': 'RAM', 'WriteCoefs_g': False, 'CoefRamReadback_g': False}, pre_config=cosim, short_name='RAM-no-write')

    # Round/Sat
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat}, pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    # Overflow
    cosim_overflow = partial(cosim, test_mode='overflow')
    named_config(tb, default_generics | {'OutFmt_g': '(1,-1,15)', 'Round_g': 'Trunc_s', 'Saturate_g': 'None_s', 'Taps_g': 13}, pre_config=cosim_overflow, short_name='Overflow')
    # Accumulator wider than 53 bits (requires an exact model)
    named_config(tb, default_generics | {'InFmt_g': '(1,0,26)', 'CoefFmt_g': '(1,0,26)', 'OutFmt_g': '(1,0,40)'}, pre_config=cosim, short_name='WideAccu')

    ### olo_fix_fir_dec_ser_chpar ###
    tb = olo_tb.test_bench('olo_fix_fir_dec_ser_chpar_tb')
    default_generics = {
        'InFmt_g'          : '(1,0,15)',
        'OutFmt_g'         : '(1,-1,17)',
        'CoefFmt_g'        : '(1,0,17)',
        'CoefStorageType_g': 'ROM',
        'CoefRamReadback_g': False,
        'Channels_g'       : 2,
        'Ratio_g'          : 4,
        'Taps_g'           : 16,
        'MultRegs_g'       : 1,
        'RuntimeCfg_g'     : True,
        'Round_g'          : 'NonSymPos_s',
        'Saturate_g'       : 'Sat_s',
        'WriteCoefs_g'     : 'False',
        'GuardBits_g'      : 1
    }
    # The bit-true model and cosimulation are shared with olo_fix_fir_dec_ser_tdm (same filter math,
    # per-channel stimulus/reference files are reused). Hence the cosim is called from there.
    cosim = olo_fix_fir_dec_ser_chtdm.cosim.cosim

    named_config(tb, default_generics, pre_config=cosim, short_name='default')

    #Different single-settings
    named_config(tb, default_generics | {'Channels_g': 1, 'Ratio_g': 3, 'Taps_g': 5, 'MultRegs_g': 2, 'RuntimeCfg_g': False}, pre_config=cosim, short_name='ch1-r3-taps5-regs2')
    named_config(tb, default_generics | {'Channels_g': 4}, pre_config=cosim, short_name='ch4')
    named_config(tb, default_generics | {'Ratio_g': 1}, pre_config=cosim, short_name='ratio1')
    named_config(tb, default_generics | {'Ratio_g': 1, 'RuntimeCfg_g': False}, pre_config=cosim, short_name='ratio1-fixed')

    # Different coef-storage
    named_config(tb, default_generics | {'CoefStorageType_g': 'RAM', 'WriteCoefs_g': True, 'CoefRamReadback_g': True}, pre_config=cosim, short_name='RAM-write')
    named_config(tb, default_generics | {'CoefStorageType_g': 'RAM', 'WriteCoefs_g': False, 'CoefRamReadback_g': False}, pre_config=cosim, short_name='RAM-no-write')

    # Round/Sat
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat}, pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    # Overflow
    cosim_overflow = partial(cosim, test_mode='overflow')
    named_config(tb, default_generics | {'OutFmt_g': '(1,-1,15)', 'Round_g': 'Trunc_s', 'Saturate_g': 'None_s', 'Taps_g': 13}, pre_config=cosim_overflow, short_name='Overflow')
    # Accumulator wider than 53 bits (requires an exact model)
    named_config(tb, default_generics | {'InFmt_g': '(1,0,26)', 'CoefFmt_g': '(1,0,26)', 'OutFmt_g': '(1,0,40)'}, pre_config=cosim, short_name='WideAccu')

    ### olo_fix_fir_dec_semi_chtdm ###
    tb = olo_tb.test_bench('olo_fix_fir_dec_semi_chtdm_tb')
    default_generics = {
        'InFmt_g'              : '(1,0,15)',
        'OutFmt_g'             : '(1,-1,17)',
        'CoefFmt_g'            : '(1,0,17)',
        'CoefStorageType_g'    : 'ROM',
        'CoefRamReadback_g'    : False,
        'Channels_g'           : 2,
        'Ratio_g'              : 4,
        'Taps_g'               : 16,
        'Multipliers_g'        : 4,
        'MultRegs_g'           : 1,
        'FullInpRateSupport_g' : False,
        'Round_g'              : 'NonSymPos_s',
        'Saturate_g'           : 'Sat_s',
        'WriteCoefs_g'         : 'False',
        'GuardBits_g'          : 1
    }
    # The bit-true model and cosimulation are shared with olo_fix_fir_dec_ser_chtdm (same filter
    # math, per-channel stimulus/reference files are reused). Hence the cosim is called from there.
    cosim = olo_fix_fir_dec_ser_chtdm.cosim.cosim

    named_config(tb, default_generics, pre_config=cosim, short_name='default')

    # Different single-settings
    named_config(tb, default_generics | {'Channels_g': 4, 'Ratio_g': 3, 'Taps_g': 5, 'Multipliers_g': 2, 'MultRegs_g': 2}, pre_config=cosim, short_name='ch4-r3-taps5-mul2')
    named_config(tb, default_generics | {'Multipliers_g': 1}, pre_config=cosim, short_name='mul1')
    named_config(tb, default_generics | {'Multipliers_g': 16, 'Taps_g': 16}, pre_config=cosim, short_name='fully-parallel')
    named_config(tb, default_generics | {'Multipliers_g': 3, 'Taps_g': 17}, pre_config=cosim, short_name='taps17-mul3')
    named_config(tb, default_generics | {'Channels_g' : 1}, pre_config=cosim, short_name='ch1')
    named_config(tb, default_generics | {'Ratio_g': 1}, pre_config=cosim, short_name='ratio1')

    # Full input rate support
    named_config(tb, default_generics | {'FullInpRateSupport_g': True, 'Ratio_g': 8, 'Multipliers_g': 2}, pre_config=cosim, short_name='fullrate')
    named_config(tb, default_generics | {'FullInpRateSupport_g': True, 'Ratio_g': 8, 'Multipliers_g': 2, 'Channels_g': 1}, pre_config=cosim, short_name='fullrate-1ch')


    # Different coef-storage
    named_config(tb, default_generics | {'CoefStorageType_g': 'RAM', 'WriteCoefs_g': True, 'CoefRamReadback_g': True}, pre_config=cosim, short_name='RAM-write')
    named_config(tb, default_generics | {'CoefStorageType_g': 'RAM', 'WriteCoefs_g': False, 'CoefRamReadback_g': False}, pre_config=cosim, short_name='RAM-no-write')

    # Round/Sat
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat}, pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    # Overflow
    cosim_overflow = partial(cosim, test_mode='overflow')
    named_config(tb, default_generics | {'OutFmt_g': '(1,-1,15)', 'Round_g': 'Trunc_s', 'Saturate_g': 'None_s', 'Taps_g': 13}, pre_config=cosim_overflow, short_name='Overflow')
    # Accumulator wider than 53 bits (requires an exact model)
    named_config(tb, default_generics | {'InFmt_g': '(1,0,26)', 'CoefFmt_g': '(1,0,26)', 'OutFmt_g': '(1,0,40)'}, pre_config=cosim, short_name='WideAccu')

    ### olo_fix_fir_dec_par_chtdm ###
    tb = olo_tb.test_bench('olo_fix_fir_dec_par_chtdm_tb')
    default_generics = {
        'InFmt_g'        : '(1,0,15)',
        'OutFmt_g'       : '(1,-1,17)',
        'CoefFmt_g'      : '(1,0,17)',
        'CoefWritable_g' : False,
        'Channels_g'     : 2,
        'Ratio_g'        : 4,
        'Taps_g'         : 16,
        'IsSymmetric_g'  : False,
        'MultRegs_g'     : 1,
        'Round_g'        : 'NonSymPos_s',
        'Saturate_g'     : 'Sat_s',
        'WriteCoefs_g'   : False,
        'GuardBits_g'    : 1
    }
    # The bit-true model and cosimulation are shared with olo_fix_fir_dec_ser_chtdm (same filter
    # math, per-channel stimulus/reference files are reused). Hence the cosim is called from there.
    cosim = olo_fix_fir_dec_ser_chtdm.cosim.cosim

    named_config(tb, default_generics, pre_config=cosim, short_name='default')

    # Different single-settings
    named_config(tb, default_generics | {'Channels_g': 1}, pre_config=cosim, short_name='ch1')
    named_config(tb, default_generics | {'Channels_g': 3, 'Ratio_g': 3, 'Taps_g': 5, 'MultRegs_g': 2}, pre_config=cosim, short_name='ch3-r3-taps5-mr2')
    named_config(tb, default_generics | {'Channels_g': 130, 'Taps_g': 3, 'Ratio_g': 1}, pre_config=cosim, short_name='bram-delay')
    named_config(tb, default_generics | {'Ratio_g': 1}, pre_config=cosim, short_name='ratio1')
    named_config(tb, default_generics | {'Ratio_g': 1, 'Channels_g': 1, 'Taps_g': 2}, pre_config=cosim, short_name='ratio1-ch1-taps2')
    named_config(tb, default_generics | {'Taps_g': 17, 'GuardBits_g': 3}, pre_config=cosim, short_name='taps17-guard3')

    # Coefficient handling
    named_config(tb, default_generics | {'CoefWritable_g': True}, pre_config=cosim, short_name='writable-init')
    named_config(tb, default_generics | {'CoefWritable_g': True, 'WriteCoefs_g': True}, pre_config=cosim, short_name='writable-write')
    named_config(tb, default_generics | {'CoefWritable_g': True, 'WriteCoefs_g': True, 'Taps_g': 5, 'Channels_g': 1}, pre_config=cosim, short_name='writable-write-taps5')

    # Taps with coefficients fixed to zero are implemented without multiplier
    named_config(tb, default_generics | {'Ratio_g': 2, 'Taps_g': 17, 'MultRegs_g': 2}, pre_config=partial(cosim, test_mode='halfband'), short_name='halfband')

    # Round/Sat
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat}, pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    # Overflow
    cosim_overflow = partial(cosim, test_mode='overflow')
    named_config(tb, default_generics | {'OutFmt_g': '(1,-1,15)', 'Round_g': 'Trunc_s', 'Saturate_g': 'None_s', 'Taps_g': 13}, pre_config=cosim_overflow, short_name='Overflow')
    # Accumulator wider than 53 bits (requires an exact model)
    named_config(tb, default_generics | {'InFmt_g': '(1,0,26)', 'CoefFmt_g': '(1,0,26)', 'OutFmt_g': '(1,0,40)'}, pre_config=cosim, short_name='WideAccu')

    # Symmetric filters (even and odd number of taps)
    sym_generics = default_generics | {'IsSymmetric_g': True}
    named_config(tb, sym_generics, pre_config=cosim, short_name='sym-even')
    named_config(tb, sym_generics | {'Taps_g': 17}, pre_config=cosim, short_name='sym-odd')
    named_config(tb, sym_generics | {'Channels_g': 1, 'Ratio_g': 1}, pre_config=cosim, short_name='sym-even-ch1')
    named_config(tb, sym_generics | {'Channels_g': 1, 'Ratio_g': 1, 'Taps_g': 17}, pre_config=cosim, short_name='sym-odd-ch1')
    named_config(tb, sym_generics | {'Channels_g': 1, 'Ratio_g': 1, 'Taps_g': 2}, pre_config=cosim, short_name='sym-taps2')
    named_config(tb, sym_generics | {'CoefWritable_g': True}, pre_config=cosim, short_name='sym-writable-init')
    named_config(tb, sym_generics | {'CoefWritable_g': True, 'WriteCoefs_g': True}, pre_config=cosim, short_name='sym-even-writable-write')
    named_config(tb, sym_generics | {'CoefWritable_g': True, 'WriteCoefs_g': True, 'Taps_g': 5, 'Channels_g': 1}, pre_config=cosim, short_name='sym-odd-writable-write')
    named_config(tb, sym_generics | {'Ratio_g': 2, 'Taps_g': 17, 'MultRegs_g': 2}, pre_config=partial(cosim, test_mode='halfband'), short_name='sym-halfband')
    named_config(tb, sym_generics | {'OutFmt_g': '(1,-1,15)', 'Round_g': 'Trunc_s', 'Saturate_g': 'None_s', 'Taps_g': 13}, pre_config=cosim_overflow, short_name='sym-Overflow')

    ### olo_fix_private_lin_approx_inv ###
    tb = olo_tb.test_bench('olo_fix_private_lin_approx_inv_tb')
    cosim = olo_fix_private_lin_approx_inv.cosim.cosim
    default_generics = {
        'OutFmt_g': '(0, 1, 18)',
        'InFmt_g': '(0, 0, 20)',
        'MemStyle_g': 'auto',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }

    # Check bit-trueness for all precisions
    for Precision in [10, 14, 18, 20]:
        generics = default_generics | {'OutFmt_g': f'(0, 1, {Precision})',
                                       'InFmt_g': f'(0, 0, {Precision+2})'}
        named_config(tb, generics, pre_config=cosim,
                     short_name=f'precision-OutFmt_g=(0,1,{Precision})')

    # Mantissa resolutions below and above the recommended one
    for InFmt in ['(0, 0, 10)', '(0, 0, 32)']:
        named_config(tb, default_generics | {'InFmt_g': InFmt}, pre_config=cosim,
                     short_name=f'InFmt_g={InFmt}')

    # Memory styles
    for MemStyle in ['block', 'distributed']:
        named_config(tb, default_generics | {'MemStyle_g': MemStyle}, pre_config=cosim,
                     short_name=f'MemStyle_g={MemStyle}')

    # Round / Saturate
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat},
                         pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    ### olo_fix_inv ###
    tb = olo_tb.test_bench('olo_fix_inv_tb')
    cosim = olo_fix_inv.cosim.cosim
    default_generics = {
        'OutFmt_g': '(0, 8, 12)',
        'InFmt_g': '(0, 0, 16)',
        'PrecisionBits_g': 18,
        'MemStyle_g': 'auto',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }

    # All precisions
    for Precision in [10, 14, 18, 20]:
        named_config(tb, default_generics | {'PrecisionBits_g': Precision}, pre_config=cosim,
                     short_name=f'PrecisionBits_g={Precision}')

    # Input formats - unsigned/signed, integer bits, formats not containing 1.0 and the smallest
    # format supported (two bits). The output format is chosen to cover the results.
    in_out_fmts = [('(0, 0, 16)', '(0, 17, 8)'), ('(0, 8, 8)', '(0, 9, 12)'),
                   ('(1, 0, 15)', '(1, 16, 8)'), ('(1, 7, 8)', '(1, 9, 12)'),
                   ('(0, -2, 18)', '(0, 17, 4)'), ('(0, 12, -4)', '(0, 5, 16)'),
                   ('(1, 1, 1)', '(1, 2, 12)'), ('(0, 0, 33)', '(0, 34, 4)'),
                   ('(0, -20, 40)', '(0, 41, 0)'), ('(0, 0, 2)', '(0, 3, 4)'),
                   ('(1, 30, 30)', '(1, 31, 40)'), ('(1, 127, 128)', '(1, 129, 20)')]
    for InFmt, OutFmt in in_out_fmts:
        named_config(tb, default_generics | {'InFmt_g': InFmt, 'OutFmt_g': OutFmt},
                     pre_config=cosim, short_name=f'InFmt_g={InFmt}')

    # Round / Saturate
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat},
                         pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    ### olo_fix_private_lin_approx_sqrt ###
    tb = olo_tb.test_bench('olo_fix_private_lin_approx_sqrt_tb')
    cosim = olo_fix_private_lin_approx_sqrt.cosim.cosim
    default_generics = {
        'OutFmt_g': '(0, 0, 18)',
        'InFmt_g': '(0, 0, 20)',
        'MemStyle_g': 'auto',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }

    # Check bit-trueness for all precisions
    for Precision in [10, 14, 18, 20]:
        generics = default_generics | {'OutFmt_g': f'(0, 0, {Precision})',
                                       'InFmt_g': f'(0, 0, {Precision+2})'}
        named_config(tb, generics, pre_config=cosim,
                     short_name=f'precision-OutFmt_g=(0,0,{Precision})')

    # Input resolutions below and above the recommended one
    for InFmt in ['(0, 0, 10)', '(0, 0, 32)']:
        named_config(tb, default_generics | {'InFmt_g': InFmt}, pre_config=cosim,
                     short_name=f'InFmt_g={InFmt}')

    # Round / Saturate
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat},
                         pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    ### olo_fix_sqrt ###
    tb = olo_tb.test_bench('olo_fix_sqrt_tb')
    cosim = olo_fix_sqrt.cosim.cosim
    default_generics = {
        'OutFmt_g': '(0, 2, 14)',
        'InFmt_g': '(0, 4, 16)',
        'PrecisionBits_g': 18,
        'MemStyle_g': 'auto',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }

    # All precisions
    for Precision in [10, 14, 18, 20]:
        named_config(tb, default_generics | {'PrecisionBits_g': Precision}, pre_config=cosim,
                     short_name=f'PrecisionBits_g={Precision}')

    # Input formats - both parities of the integer bits, formats not containing 1.0 and the
    # smallest format supported (5 bits). The output format is chosen to cover the results.
    in_out_fmts = [('(0, 0, 16)', '(0, 1, 16)'), ('(0, 8, 8)', '(0, 5, 12)'),
                   ('(0, 3, 13)', '(0, 3, 14)'), ('(0, 7, 9)', '(0, 5, 12)'),
                   ('(0, -2, 18)', '(0, 0, 16)'), ('(0, 12, -4)', '(0, 7, 8)'),
                   ('(0, 1, 4)', '(0, 2, 12)'), ('(0, 0, 33)', '(0, 1, 20)'),
                   ('(0, -20, 40)', '(0, -9, 24)'), ('(0, 0, 5)', '(0, 1, 5)')]
    for InFmt, OutFmt in in_out_fmts:
        named_config(tb, default_generics | {'InFmt_g': InFmt, 'OutFmt_g': OutFmt},
                     pre_config=cosim, short_name=f'InFmt_g={InFmt}')

    # Round / Saturate - the output format is too small for the largest results, hence saturation
    # is exercised
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'OutFmt_g': '(0, 0, 8)', 'Round_g': Round,
                                                 'Saturate_g': Sat},
                         pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    ### olo_fix_private_lin_approx_log2 ###
    tb = olo_tb.test_bench('olo_fix_private_lin_approx_log2_tb')
    cosim = olo_fix_private_lin_approx_log2.cosim.cosim
    default_generics = {
        'OutFmt_g': '(0, 0, 18)',
        'InFmt_g': '(0, 0, 20)',
        'MemStyle_g': 'auto',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }

    # Check bit-trueness for all precisions
    for Precision in [10, 14, 18, 20]:
        generics = default_generics | {'OutFmt_g': f'(0, 0, {Precision})',
                                       'InFmt_g': f'(0, 0, {Precision+2})'}
        named_config(tb, generics, pre_config=cosim,
                     short_name=f'precision-OutFmt_g=(0,0,{Precision})')

    # Input resolutions below and above the recommended one
    for InFmt in ['(0, 0, 10)', '(0, 0, 32)']:
        named_config(tb, default_generics | {'InFmt_g': InFmt}, pre_config=cosim,
                     short_name=f'InFmt_g={InFmt}')

    # Round / Saturate
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat},
                         pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    ### olo_fix_log2 ###
    tb = olo_tb.test_bench('olo_fix_log2_tb')
    cosim = olo_fix_log2.cosim.cosim
    default_generics = {
        'OutFmt_g': '(1, 4, 12)',
        'InFmt_g': '(0, 8, 8)',
        'MemStyle_g': 'auto',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }

    # All precisions - selected through the fractional bits of the output format. The list covers
    # all tables, formats between two tables and the case of no fractional bits at all.
    for OutFrac in [0, 10, 11, 14, 18, 19, 20]:
        named_config(tb, default_generics | {'OutFmt_g': f'(1, 4, {OutFrac})'}, pre_config=cosim,
                     short_name=f'OutFrac={OutFrac}')

    # Without fractional bits - the approximation is omitted if the fractional part cannot affect
    # the result. The last two configurations keep it because the fractional part decides on ties.
    for OutFrac, Round in [(0, 'Trunc_s'), (-2, 'NonSymPos_s'), (-1, 'NonSymNeg_s'), (-1, 'ConvEven_s')]:
        named_config(tb, default_generics | {'OutFmt_g': f'(1, 4, {OutFrac})', 'Round_g': Round},
                     pre_config=cosim, short_name=f'OutFrac={OutFrac}-Round={Round}')

    # Input formats - integer bits only, fractional bits only, formats not containing 1.0 and the
    # smallest format supported (two bits). The output format is chosen to cover the results.
    in_out_fmts = [('(0, 0, 16)', '(1, 5, 12)'), ('(0, 16, 0)', '(1, 5, 12)'),
                   ('(0, -2, 18)', '(1, 5, 12)'), ('(0, 12, -4)', '(1, 4, 12)'),
                   ('(0, 1, 1)', '(1, 2, 12)'), ('(0, 0, 33)', '(1, 6, 12)'),
                   ('(0, -20, 40)', '(1, 6, 12)'), ('(0, 0, 2)', '(1, 2, 12)'),
                   ('(0, 20, 20)', '(1, 6, 12)')]
    for InFmt, OutFmt in in_out_fmts:
        named_config(tb, default_generics | {'InFmt_g': InFmt, 'OutFmt_g': OutFmt},
                     pre_config=cosim, short_name=f'InFmt_g={InFmt}')

    # Round / Saturate - the output format is too small for the results, hence saturation is
    # exercised (negative results saturate to zero in the unsigned format)
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'OutFmt_g': '(0, 2, 6)', 'Round_g': Round,
                                                 'Saturate_g': Sat},
                         pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    ### olo_fix_lin_approx ###
    # Entities and testbenches are generated through <root>/sim/codegen.py, which is executed before
    # VUnit detects files. The generated testbenches check the HDL against the Python model.
    for name in olo_fix_lin_approx.lin_approx_codegen.SAMPLES.keys():
        tb = olo_tb.test_bench(f'olo_fix_lin_approx_{name}_tb')
        named_config(tb, {}, short_name='default')

    # Plain VHDL (non-VUnit) testbench generated by olo_fix_lin_approx, executed through a VUnit wrapper
    tb = olo_tb.test_bench('olo_fix_lin_approx_plain_tb')
    named_config(tb, {}, short_name='default')

    ### olo_fix_private_lin_approx_qsin ###
    tb = olo_tb.test_bench('olo_fix_private_lin_approx_qsin_tb')
    cosim = olo_fix_private_lin_approx_qsin.cosim.cosim
    default_generics = {
        'OutFmt_g': '(1, 0, 16)',
        'InFmt_g': '(0, -2, 20)',
        'UsePortB_g': True,
        'MemStyle_g': 'auto',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }

    # Check bit-trueness for all scalings
    for IntBits in [0, 1]:
        for FracBits in range(10, 21):
            generics = default_generics | {'OutFmt_g': f'(1, {IntBits}, {FracBits})',
                                           'InFmt_g': f'(0, -2, {FracBits+4})'}
            named_config(tb, generics, pre_config=cosim,
                         short_name=f'formats-OutFmt_g=(1,{IntBits},{FracBits})')

    # Inputs not wider than the table index are zero padded (256 points -> 8 index bits). Only the
    # boundary case is tested here, narrower inputs are covered by the olo_fix_sin configurations.
    InFmt = '(0, -2, 10)'
    named_config(tb, default_generics | {'InFmt_g': InFmt}, pre_config=cosim,
                 short_name=f'padding-InFmt_g={InFmt}')

    # Single table read port and different memory styles
    named_config(tb, default_generics | {'UsePortB_g': False}, pre_config=cosim,
                 short_name='port-a-only')

    # Round / Saturate
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat},
                         pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    ### olo_fix_sin ###
    tb = olo_tb.test_bench('olo_fix_sin_tb')
    cosim = olo_fix_sin.cosim.cosim
    default_generics = {
        'OutFmt_g': '(1, 0, 16)',
        'InFmt_g': '(0, 0, 20)',
        'CosOutput_g': True,
        'MemStyle_g': 'auto',
        'Round_g': 'NonSymPos_s',
        'Saturate_g': 'Sat_s'
    }

    # Smallest, largest and one intermediate table for both scalings
    for IntBits in [0, 1]:
        for FracBits in [10, 16, 20]:
            generics = default_generics | {'OutFmt_g': f'(1, {IntBits}, {FracBits})',
                                           'InFmt_g': f'(0, 0, {FracBits+4})'}
            named_config(tb, generics, pre_config=cosim,
                         short_name=f'formats-OutFmt_g=(1,{IntBits},{FracBits})')

    # Input formats
    for InFmt in ['(0, 2, 20)', '(1, 0, 20)', '(1, 3, 20)', '(0, -2, 20)', '(1, -1, 16)',
                  '(0, 0, 11)']:
        named_config(tb, default_generics | {'InFmt_g': InFmt}, pre_config=cosim,
                     short_name=f'InFmt_g={InFmt}')

    # Low phase resolution (zero padded): minimum input width with the smallest table, signed
    # input with the largest table (padding itself is covered by the olo_fix_lin_approx_qsin tests)
    for OutFmt, InFmt in [('(1, 0, 10)', '(0, 0, 3)'), ('(1, 1, 20)', '(1, 1, 10)')]:
        named_config(tb, default_generics | {'OutFmt_g': OutFmt, 'InFmt_g': InFmt}, pre_config=cosim,
                     short_name=f'padding-OutFmt_g={OutFmt}-InFmt_g={InFmt}')

    # Sine only (single table read port)
    named_config(tb, default_generics | {'CosOutput_g': False}, pre_config=cosim,
                 short_name='sin-only')

    # Round / Saturate
    for Round in ['Trunc_s', 'NonSymPos_s']:
        for Sat in ['None_s', 'Sat_s']:
            named_config(tb, default_generics | {'Round_g': Round, 'Saturate_g': Sat},
                         pre_config=cosim, short_name=f'Round={Round}-Sat={Sat}')

    ### olo_fix_dds ###
    tb = olo_tb.test_bench('olo_fix_dds_tb')
    cosim = olo_fix_dds.cosim.cosim
    default_generics = {
        'Channels_g': 1,
        'PhaseFmt_g': '(0, 0, 32)',
        'OutFmt_g': '(1, 0, 16)',
        'Round_g': 'NonSymPos_s',
        'DelayResource_g': 'AUTO'
    }

    # Channel counts (1 = no storage, 2 = single register, others = SRL)
    for Channels in [1, 2, 5]:
        named_config(tb, default_generics | {'Channels_g': Channels}, pre_config=cosim,
                     short_name=f'Channels_g={Channels}')

    # Formats - phase narrower than OutFmt_g.F + 3 (no rounding) and both output scalings
    for PhaseFmt, OutFmt in [('(0, 0, 16)', '(1, 0, 16)'), 
                             ('(0, 0, 32)', '(1, 1, 10)'),
                             ('(0, 0, 28)', '(1, 0, 20)'),
                             # Very narrow phases (zero padded internally for olo_fix_sin)
                             ('(0, 0, 1)', '(1, 0, 16)'),
                             ('(0, 0, 2)', '(1, 1, 10)'),
                             # Very wide phases (> float precision)
                             ('(0, 0, 54)', '(1, 0, 16)'), ('(0, 0, 64)', '(1, 1, 18)')]:
        named_config(tb, default_generics | {'Channels_g': 3, 'PhaseFmt_g': PhaseFmt, 'OutFmt_g': OutFmt},
                     pre_config=cosim, short_name=f'PhaseFmt_g={PhaseFmt}-OutFmt_g={OutFmt}')

    # Rounding
    named_config(tb, default_generics | {'Round_g': 'Trunc_s'}, pre_config=cosim,
                 short_name='Round=Trunc_s')


    ### olo_fix_lin_approx ###
    # Entities and testbenches are generated through <root>/sim/codegen.py, which is executed before
    # VUnit detects files. The generated testbenches check the HDL against the Python model.
    for name in olo_fix_lin_approx.lin_approx_codegen.SAMPLES.keys():
        tb = olo_tb.test_bench(f'olo_fix_lin_approx_{name}_tb')
        named_config(tb, {}, short_name=name)
