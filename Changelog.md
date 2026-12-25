<img src="./doc/Logo.png" alt="Logo" width="400">

# Changelog

## 4.8.1

23-Dec-2026

### Added Features

- _olo_base_pkg_math_: Added _toString()_ for _real_ (17 significant digits)
  - Contributed by: [obruendl](https://github.com/obruendl)

### Backward Compatible Changes

- _olo_base_delay_: The minimum value of _BramThreshold_g_ is reduced from 4 to 3. BlockRAM can now be selected
  automatically for _Delay_g_ = 3 (same as for _Resource_g_ = "BRAM")
  - Contributed by: [obruendl](https://github.com/obruendl)

- _olo_axi_master_simple_ and _olo_axi_master_full_: Defined the behavior for commands with transfer size zero (which
  are not supported). Such commands are discarded and lock the affected command interface until reset. An error is
  reported in simulation.
  - Contributed by: [obruendl](https://github.com/obruendl)

- Various documentation improvements
  - Contributed by: [obruendl](https://github.com/obruendl)

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fixed multi-master operation of _olo_intf_i2c_master_ with masters running at different SCL frequencies
  - Clock synchronization according to the I2C specification is now implemented
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_axi_master_full_ consuming a command without handshake in the first cycle after reset
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed two bugs in _olo_axi_lite_slave_
  - Unaligned reads presented the unaligned address on _Rb_Addr_ (writes cleared the unused LSBs as documented)
  - Read data arriving in the last cycle before the read timeout was replaced by an SLVERR response (with
    _ReadTimeoutClks_g_ = 1 every read failed)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_base_reset_gen_ generating a reset pulse one cycle shorter than _RstPulseCycles_g_ for
  _AsyncResetOutput_g_ = false
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_base_fifo_packet_ overwriting stored data when a packet was dropped while the FIFO was full
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_base_cam_ corrupting the stored entry when _Wr_Clear_ was applied with content not stored in _Wr_Addr_
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_base_strobe_div_ dropping every second strobe for strobes in consecutive cycles with _Latency_g_ = 1
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_base_strobe_gen_ rejecting ratios between 214'748'000 and the documented limit of 2'147'483'000
  - Also affected _olo_intf_clk_meas_ for _ClkFrequency_g_ above 214.7 MHz
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed several bugs in _olo_base_pkg_math_
  - _log2ceil()_ overflowed for arguments above 2^30 (e.g. _olo_intf_clk_meas_ failed for _MaxClkTestFrequency_g_
    above ~1.07 GHz)
  - _maxArray()_ returned 0 for arrays with only negative values and _minArray()_ returned 0 for arrays with only
    positive values
  - _fromString()_ was imprecise for values with many digits and overflowed for integer parts of 2^31 or more. It is
    now precise within a few LSBs for magnitudes between 1e-100 and 1e100.
  - _toString()_ used _real'image()_, which only prints 7 significant digits in Questa. Coefficients passed through
    it lost precision (e.g. _olo_fix_fir_dec_semi_chtdm_ with coefficients of more than ~23 bits in Questa). It now
    prints 17 significant digits on all tools.
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _flattenStlvArray()_ and _unflattenStlvArray()_ in _olo_base_pkg_array_ for arrays/vectors not starting at
  index 0 (slices)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_base_prbs_ failing in simulation (integer overflow) for polynomials of 32 bits or more with the seed MSB
  set
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_base_ram_sp_, _olo_base_ram_sdp_ and _olo_base_ram_tdp_ treating _InitFormat_g_ = "none" (lower case)
  differently from "NONE"
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed the _olo_base_ram_sdp_ constraints not detecting LUTRAM on 7-series devices (Vivado)
  - Contributed by: [chrbirks](https://github.com/chrbirks)

- Fixed _olo_intf_spi_master_ failing in simulation for _CsHighTime_g_ = 0.0
  - Contributed by: [obruendl](https://github.com/obruendl)

- Restricted _TransWidth_g_ of _olo_intf_spi_slave_ to >= 2 (1 never worked)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed two bugs in _olo_fix_bin_div_
  - Wrong results for unsigned denominators and missing saturation for numerators with many more integer bits than
    the output (VHDL and Python model)
  - In _Mode_g_ = "SERIAL", a sample presented in the first cycle after reset was consumed without handshake
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_fix_mov_avg_ wrapping negative averages for signed inputs and unsigned outputs with
  _GainCorrType_g_ = "EXACT" (instead of saturating them to zero). Also removed a debug print from the Python model.
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_fix_cplx_addsub_ asserting _Out_Last_ too early for _RoundReg_g_ or _SatReg_g_ = "AUTO"
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_fix_fir_dec_ser_chpar_ and _olo_fix_fir_dec_ser_chtdm_ for _MaxRatio_g_ = 1 (no decimation)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Restricted _MultRegs_g_ of _olo_fix_madd_ to >= 1 (0 never worked)
  - Also affected _olo_fix_cplx_mult_ and _olo_fix_mix_c2r_ for _IqHandling_g_ = "Parallel"
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_fix_sin_ for phase inputs with fewer fractional bits than the table index (now zero padded, as
  documented)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _olo_fix_dds_ for phase formats with less than three fractional bits
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed _fixDynShift()_ in _olo_fix_pkg_ losing input bits for shift ranges not containing zero (usage within
  _Open Logic_ was not affected)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Fixed several bugs in the _olo_fix_ Python models
  - _olo_fix_fir_dec_: Calculate exactly instead of in floating point (results were not bit-true for accumulators
    or intermediate sums wider than 53 bits)
  - _olo_fix_dds_: Support phase formats wider than 53 bits and inputs of any length
  - _olo_fix_cplx_mult_, _olo_fix_cplx_addsub_ (and hence _olo_fix_mix_r2c_, _olo_fix_mix_c2r_): Quantize inputs
    like all other models (results for already quantized inputs are unchanged)
  - _olo_fix_cosim_: Support formats wider than 53 bits in _write_cosim_file()_
  - Contributed by: [obruendl](https://github.com/obruendl)

### Reporters

- None

### Contributors

- [chrbirks](https://github.com/chrbirks)
- [obruendl](https://github.com/obruendl)

## 4.8.0

11-Nov-2026

### Added Features

- Added _olo_fix_dds_
  - Direct digital synthesizer (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_log2_
  - Base-2 logarithm approximation (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_fir_dec_par_chtdm_
  - Fully parallel FIR decimator with TDM channel handling and optional coefficient symmetry (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_cic_intp_tdm_par_
  - CIC interpolator with TDM input and parallel output (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added TDM (multi-channel) support to _olo_fix_mov_avg_ (new generic _Channels_g_, ports _In_Last_ and _Out_Last_)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added A-cascade support to _olo_fix_madd_ (new generic _ACascade_g_ and port _ACascOut_)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added option to generate a plain VHDL testbench (no VUnit required) for _olo_fix_lin_approx_ (`vunit=False`)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Various documentation improvements
  - Documented that _olo_ft_ entities require TMR synthesis for all logic outside RAM storage
  - Some contributed by: [obruendl](https://github.com/obruendl)

### Backward Compatible Changes

- _olo_fix_fir_dec_semi_chtdm_: Accumulator and MACC chain now operate in _AccuFmt_ instead of a full-precision
  format, which allows mapping the MACC chain to DSP cascade paths (results unchanged)
  - Contributed by: [obruendl](https://github.com/obruendl)

- _olo_fix_lin_approx_ code generator now uses hex instead of binary tables
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added support for code coverage with NVC
  - Contributed by: [obruendl](https://github.com/obruendl) and [tasgomes](https://github.com/tasgomes)

- _olo_axi_master_simple_ and _olo_axi_master_full_: The documented limit for _UserTransactionSizeBits_g_ was
  corrected to what actually works (see bugfixes). All configurations that elaborated before still do.
  - Contributed by: [Rustyqt](https://github.com/Rustyqt)

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fixed several bugs in _olo_axi_master_simple_ (also affecting _olo_axi_master_full_, which uses it)
  - Read error on a beat other than the last one of a burst was lost (_Rd_Done_ reported instead of _Rd_Error_)
  - If the last transaction of a user transfer failed, the error was reported for the _next_ user transfer
    (_Wr_Error_/_Rd_Error_ although all of its transactions succeeded)
  - Transfers split into several transactions (more than _AxiMaxBeats_g_ beats or crossing a 4 KB boundary) with
    _AxiMaxBeats_g_ < _AxiDataWidth_g_/8 (e.g. _AxiMaxBeats_g_ = 1 to 3 at 32 bit) reused the start address for all
    transactions. Reads returned the data of the first transaction repeatedly and writes all went to the first
    address, without any error being reported.
  - Overflow at the first transfer for large _AxiMaxBeats_g_ at wide data (512 bit with _AxiMaxBeats_g_ = 256,
    1024 bit with _AxiMaxBeats_g_ >= 128)
  - Elaboration failure for _UserTransactionSizeBits_g_ smaller than the beat counter width (e.g.
    _UserTransactionSizeBits_g_ = 6 with _AxiMaxBeats_g_ = 256)
  - numeric_std metavalue warnings after reset until the first command
  - Contributed by: [Rustyqt](https://github.com/Rustyqt)

- Fixed several bugs in _olo_axi_master_full_
  - _UserDataWidth_g_ = 8: Write commands waited for one data word more than their size and never completed
  - _UserDataWidth_g_ > 8: Write commands of a size between 2^_UserTransactionSizeBits_g_ - _UserDataWidth_g_/8 + 1
    and 2^_UserTransactionSizeBits_g_ - 1 bytes never completed (and the next write command was accepted but never
    issued)
  - _AxiDataWidth_g_ = 8 failed with a bound check failure at simulation start
  - Elaboration failure for _AxiAddrWidth_g_ close to _UserTransactionSizeBits_g_ (e.g. default
    _UserTransactionSizeBits_g_ = 24 at 32-bit data failed for all _AxiAddrWidth_g_ up to 26). The documented limit
    is now _UserTransactionSizeBits_g_ < _AxiAddrWidth_g_ - 1 and is checked by an assertion.
  - Contributed by: [Rustyqt](https://github.com/Rustyqt)

### Reporters

- [Rustyqt](https://github.com/Rustyqt)

### Contributors

- [obruendl](https://github.com/obruendl)
- [Rustyqt](https://github.com/Rustyqt)
- [tasgomes](https://github.com/tasgomes)

## 4.7.0

28-Sep-2026

### Added Features

- Added _olo_ft_ area (fault tolerance)
  - _olo_ft_pkg_ecc_, _olo_ft_ecc_encode_ and _olo_ft_ecc_decode_ (SECDED ECC codec)
  - _olo_ft_ram_sp_, _olo_ft_ram_sdp_ and _olo_ft_ram_tdp_ (ECC-protected RAMs)
  - _olo_ft_ram_sp_scrub_ and _olo_ft_ram_sdp_scrub_ (ECC-protected RAMs with memory scrubber)
  - _olo_ft_fifo_sync_ and _olo_ft_fifo_packet_ (ECC-protected FIFOs)
  - Contributed by: [Rustyqt](https://github.com/Rustyqt)

- Added _olo_base_pkg_crc_
  - Predefined CRC settings for common CRC standards
  - Contributed by: [rbrglez](https://github.com/rbrglez)

- Added _olo_fix_fir_dec_semi_chtdm_
  - FIR decimator with TDM channel handling and semi-parallel tap computation (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_lin_approx_ and _olo_fix_lin_approx_calc_
  - Bit-true model, code generator and HDL implementation for linear function approximations (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_sin_
  - Sine and cosine calculation (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_inv_
  - Inversion 1/x (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_sqrt_
  - Square root (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Various documentation improvements
  - Some contributed by: [obruendl](https://github.com/obruendl)

### Backward Compatible Changes

- Update to latest _en_cl_fix_
  - Contributed by: [obruendl](https://github.com/obruendl)

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fixed synthesis issue in _olo_base_crc_ for compilation with Vivado
  - Contributed by: [tasgomes](https://github.com/tasgomes)

### Reporters

- None

### Contributors

- [obruendl](https://github.com/obruendl)
- [Rustyqt](https://github.com/Rustyqt)
- [rbrglez](https://github.com/rbrglez)
- [tasgomes](https://github.com/tasgomes)

## 4.6.0

04-Jul-2026

### Added Features

- Added _olo_fix_mix_r2c_
  - Real to complex mixer (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_mix_c2r_
  - Complex to real mixer (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_coef_storage_
  - Fixed-point coefficient memory (RAM or ROM)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_fir_dec_ser_chtdm_
  - FIR decimator with TDM channel handling and serial tap computation (fixed-point)
  - Works with one multiplier, shared between all taps and channels
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_fir_dec_par_chtdm_
  - FIR decimator with parallel channel handling and serial tap computation (fixed-point)
  - Works with one multiplier per channel
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_mov_avg_
  - Moving average filter (fixed-point)
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added RdEna/RdValid ports to all RAMs
  - This allows for more efficient handling of RAMs with multiple cycles of read latency
  - Contributed by: [obruendl](https://github.com/obruendl)

- In _olo_intf_spi_master_ allow multiple transactions without _CSn_ going high in between
  - Contributed by: [obruendl](https://github.com/obruendl)
  - Reported by: [ffeldbauer](https://github.com/ffeldbauer)

### Backward Compatible Changes

- Speedup questa/modelsim simulation by disabling novopt
  - Contributed by: [obruendl](https://github.com/obruendl)

- Use native VUnit argument parser instead of custom code
  - Contributed by: [tasgomes](https://github.com/tasgomes)

- Optimize resource usage for _olo_fix_cplx_mult_
  - Reported by: [postoroniy](https://github.com/postoroniy)

- Improved license handling for AWS runner
  - Contributed by: [obruendl](https://github.com/obruendl)

- Quantize input to all _olo_fix_ bit-true models
  - Contributed by: [obruendl](https://github.com/obruendl)

- Unify assertion messages in VHDL
  - Print related entity in all cases
  - Contributed by: [obruendl](https://github.com/obruendl)
  - Reported by: [lukileu](https://github.com/lukileu)

- Update GitHub actions to use Node24
  - Required due to infrastructure changes on GitHub
  - Contributed by: [obruendl](https://github.com/obruendl)

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- None

### Reporters

- [postoroniy](https://github.com/postoroniy)
- [lukileu](https://github.com/lukileu)
- [ffeldbauer](https://github.com/ffeldbauer)
  
### Contributors

- [obruendl](https://github.com/obruendl)
- [tasgomes](https://github.com/tasgomes)

## 4.5.0

25-Apr-2026

### Added Features

- Added _olo_base_sample_hold_
  - Sample and hold component for bit-vectors
  - Contributed by: [obruendl](htpps://github.com/obruendl)

- Added _olo_fix_sample_hold_
  - Sample and hold component for fixed-point numbers
  - Contributed by: [obruendl](htpps://github.com/obruendl)

- Support Riviera Pro as simulator for running Open Logic regression tests
  - Contributed by: [aruede](https://github.com/aruede)
  - Note: This feature is **NOT** actively maintained by Open Logic due to the unavailability of a free or donated
   license

- Added _MaxPacketSize_g_ to _olo_base_fifo_packet_
  - Maximum packet size to accept for _olo_base_fifo_packet_ (larger packets will be dropped)
  - Contributed by: [tasgomes](https://github.com/tasgomes)

- Added _Optimization_g_ generic to _olo_base_fifo_packet_
  - Optimize for clock speed (backwards compatibility) or for no stall cycles (new)
  - Contributed by: [obruendl](https://github.com/obruendl)
  - Reported by: [tasgomes](https://github.com/tasgomes)

- Added _FeatureSet_g=DROP_SKIP_ONLY_ to _olo_base_fifo_packet_
  - Optimized implementation supporting dropping and skipping packets but not supporting repeating packets
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_cplx_mult_
  - Complex fixed-point multiplier with support for mixer operation
  - Contains 4-multiplier, 3-multiplier and TDM I/Q handling implementations
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_cplx_addsub_
  - Complex fixed-point adder/subtractor
  - Supports parallel and TDM I/Q handling
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_madd_
  - Multiply-add entity with optional pre-adder stage (used to build MACC chains e.g. for FIR filters)
  - Contributed by: [obruendl](https://github.com/obruendl)

### Backward Compatible Changes

- Various documentation improvements
  - Some contributed by: [MartinHanl](https://github.com/MartinHanl)
  - Some reported by: [absort0](https://github.com/absort0)

- Added Code of Conduct
  - Reported by: [absort0](https://github.com/absort0)
  
### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fixinternal XY-Format for olo_fix_cordic_rot when IntXyFmt_g=AUTO
  - The format in VHDL did not match documentation and the python model
  - Reported by: [abdomit](https://github.com/abdomit)

### Reporters

- [absort0](https://github.com/absort0)
- [abdomit](https://github.com/abdomit)
- [tasgomes](https://github.com/tasgomes)
  
### Contributors

- [obruendl](https://github.com/obruendl)
- [MartinHanl](https://github.com/MartinHanl)
- [aruede](https://github.com/aruede)
- [tasgomes](https://github.com/tasgomes)

## 4.4.1

10-Mar-2026

### Added Features

- Added _fixDynShift()_ function to _olo_fix_pkg_
  - Dynamically shift a fixed-point number by a variable amount of bits
  - Contributed by: [obruendl](https://github.com/obruendl)

### Backward Compatible Changes

- None

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- MAke CORDIC (rotation and vecotring) synthesizable in Mode_g=Serial
  - Affected entities: _olo_fix_cordic_rot_, _olo_fix_cordic_vect_
  - The entities did fail synthesis with the setting Mode_g=Serial
  - Reported by: [Niv Cohen](https://github.com/niv-cohen-ks)

### Reporters

- [Niv Cohen](https://github.com/niv-cohen-ks)

### Contributors

- [obruendl](https://github.com/obruendl)

## 4.4.0

28-Feb-2026

### Added Features

- Added _log2ceil()_ function for real values to _olo_base_pkg_math_
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_cic_dec_tdm_
  - CIC decimator with time-division multiplexed input and output
  - Supports one or multiple channels
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_cic_dec_par_tdm_
  - CIC decimator with parallel input and time-division multiplexed output
  - Supports one or multiple channels
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_pkg_writer_
  - Python script to automatically generate VHDL packages and verilog headers to contain data from python
  - Used to pass parameters and number formats for fixed-point processing from Python to HDL
  - Contributed by: [obruendl](https://github.com/obruendl)

### Backward Compatible Changes

- Update tools in CI Pipeline
  - Python 3.10 -> Python 3.13
  - GHDL 3.0.0 -> GHDL 4.1.0
  - NVC 1.13.3  -> NVC 1.19.0
  - VUnit 4.7.0 -> VUnit 5.0.0.dev7

- Make all string generics case-insensitive
  - Contributed by: [obruendl](https://github.com/obruendl)

- Allow _InWidth_g=_OutWidth_g_ in _olo_base_wconv_n2xn_
  - Contributed by: [obruendl](https://github.com/obruendl)

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fix TX hanshaking issue in _olo_intf_spi_slave_
  - When _Tx_Valid_ was asserted after _Tx_Ready_ data was wrongly transferred
  - Reported by: [borjarevuelta-tec](https://github.com/borjarevuelta-tec)

### Reporters

- [borjarevuelta-tec](https://github.com/borjarevuelta-tec)

### Contributors

- [obruendl](https://github.com/obruendl)

## 4.3.0

25-Jan-2026

### Added Features

- Added _olo_fix_cordic_rot_ and _olo_fix_cordic_vect_
  - CORDIC algorithm for rotation and vectoring
  - Supports pipelined and serial modes
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_fix_bin_div_
  - Binary divider for fixed-point numbers
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_base_latency_comp_
  - Latency compensation component
  - Contributed by: [obruendl](https://github.com/obruendl)

### Backward Compatible Changes

- Various documentation improvements

- Initialization improvement for _olo_base_cc_reset_
  - Use reset value as initial value to improve synthesis on Altera Arria 10
  - Contributed by: [LukiLeu](https://github.com/LukiLeu)

- Improved resource control by adding more generics to _olo_base_delay_ and _olo_base_delay_cfg_
  - Contributed by: [obruendl](https://github.com/obruendl)

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- None

### Reporters

- None

### Contributors

- [obruendl](https://github.com/obruendl)
- [LukiLeu](https://github.com/LukiLeu)

## 4.2.0

09-Dec-2025

### Added Features

- Support for Yosys toolchain
  - Synthesis attributes
  - Addition of Yosys Cologne Chip synthesis to CI workflows
  - Script to import Open Logic

- Support for Cologne Chip FPGAs
  - Yosys support (see above)
  - Addition of Cologne Chip synthesis to CI workflows
  - Tutorial

- Added _olo_base_rate_limit_
  - Contributed by: [obruendl](https://github.com/obruendl)

### Backward Compatible Changes

- Various documentation improvements
  - Some of them reported by: [rickhg12hs](https://github.com/rickhg12hs),
  [fpgauserdude](https://github.com/fpgauserdude)

- Improvement of scoped constraints (Vivado) for _olo_intf_sync_
  - Contributed by: [tasgomes](https://github.com/tasgomes)

- Add optional byte-enables to _olo_base_crc_
  - Contributed by: [rbrglez](https://github.com/rbrglez)

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fix scooped constraints (Vivado) for olo_base_ram_sdp when implemented with distributed RAM
  - Affected entities: _olo_base_ram_sdp_
  - Contributed by: [LukiLeu](https://github.com/LukiLeu), [tasgomes](https://github.com/tasgomes)

- Fix half-bit-slip in _olo_intf_uart_ depending on exact bit timing
  - Affected entities: _olo_intf_uart_
  - Reported by: [jonpovey](https://github.com/jonpovey)

### Reporters

- [rickhg12hs](https://github.com/rickhg12hs)
- [fpgauserdude](https://github.com/fpgauserdude)
- [jonpovey](https://github.com/jonpovey)

### Contributors

- [obruendl](https://github.com/obruendl)
- [rbrglez](https://github.com/rbrglez)
- [tasgomes](https://github.com/tasgomes)
- [LukiLeu](https://github.com/LukiLeu)

## 4.1.0

13-Sep-2025

### Added Features

- Added scoped constraints for _olo_base_ram_sdp_ to avoid timing violations being reported for
  implementation with distributed RAM
  - Contributed by: [tasgomes](https://github.com/tasgomes)

- Added getSetBitIndex(), getLeadingSetBitIndex() and getTrailingSetBitIndex() functions to
  _olo_base_pkg_logic_ for detecting first/last set bit in a std_logic_vector
  - Contributed by: [rbrglez](https://github.com/rbrglez)
  
- Added _olo_base_arb_wrr_ Weighted Round Robin Arbiter
  - Contributed by: [rbrglez](https://github.com/rbrglez)

- Added runtime SCL frequency selection to _olo_intf_i2c_master_
  - Contributed by: [aruede](https://github.com/aruede)

- Added _DROP_ONLY_ mode to _olo_base_fifo_packet_
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_base_crc_append_
  - Contributed by: [obruendl](https://github.com/obruendl)

- Added _olo_base_crc_check_
  - Contributed by: [obruendl](https://github.com/obruendl)

### Backward Compatible Changes

- Various documentation improvements
  - Some of them reported by: [rbrglez](https://github.com/rbrglez), [JimLewis](https://github.com/JimLewis),
    [paebbels](https://github.com/paebbels)

- Update to latest _en_cl_fix_ content available from [en_cl_fix](https://github.com/enclustra/en_cl_fix)

- CI synthesis now also checks if there are any latches
  - Contributed by: [obruendl](https://github.com/obruendl)

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fix default value of _Out_RstIn_  in _olo_base_cc_status_
  - Affected entities: _olo_base_cc_status_
  - Contributed by: [AndrzejKowalski9917](https://github.com/AndrzejKowalski9917)

- Make AXI verification components multi-instance capable
  - Affected entities: _olo_test_axi_master_vc_, _olo_test_axi_slave_vc_
  - Contributed by: [LukiLeu](https://github.com/LukiLeu)

- Fix linter errors on Windows PCs
  - Reported by: [LukiLeu](https://github.com/LukiLeu)

### Reporters

- [LukiLeu](https://github.com/LukiLeu)
- [JimLewis](https://github.com/JimLewis)
- [paebbels](https://github.com/paebbels)

### Contributors

- [obruendl](https://github.com/obruendl)
- [rbrglez](https://github.com/rbrglez)
- [LukiLeu](https://github.com/LukiLeu)
- [aruede](https://github.com/aruede)
- [tasgomes](https://github.com/tasgomes)
- [AndrzejKowalski9917](https://github.com/AndrzejKowalski9917)

## 4.0.0

26-Jun-2025

### Notes

Because the change to VHDL-2008 is non-reverse-compatible anyways, it was decided to put all pending
non-reverse-compatible changes into 4.0.0. As a result no breaking changes are foreseen in near future after 4.0.0.

### Added Features

- Added scoped constraints for Vivado to _FuseSoC_ packages.
  - Contributed by: [rbrglez](https://github.com/rbrglez)

- Added [compile_order.txt](./compile_order.txt) file to support compilation with any tool.
  - Input from the presentation at FDF25 at CERN

- CI workflow to execute synthesis for every entity in Open Logic

### Backward Compatible Changes

- Various documentation improvements
  - Some of them reported by: [tasgomes](https://github.com/tasgomes)
  - Some of them contributed by: [rbrglez](https://github.com/rbrglez), [LukiLeu](https://github.com/LukiLeu)
- Various smaller changes to the CI workflows

### Non Backward Compatible Changes

- Change language standard to VHDL-2008
  - All entities now must be compiled as VHDL-2008
  - Tool integrations are updated accordingly and will import Open Logic as VHDL-2008
  - Suggested action: Remove Open Logic from your project and re-add it using the tool integration scripts provided,
    see [HowTo](./doc/HowTo.md)

- Changed default generic values for _olo_fix_round_ and _olo_fix_saturate_ to round and saturate by default.
  - Affected entities: _olo_fix_round_, _olo_fix_saturate_
  - Reason: Instantiating those entities for NOT executing the corresponding operation (as it was the default before)
    does not make much sense.

- Remove unused generics
  - _olo_base_cam_ - removed _RamBlockWidth_g_
  - _olo_base_prbs_ - removed deprecated _LfsrWidth_g_
  - _olo_base_crc_ - removed _CrcWidth_g_
  - Reason: Code cleanup

- Harmonized polynomial handling between _olo_base_prbs_ and _olo_base_crc_
  - Affected entities: _olo_base_crc_
  - _Polynomial_g_, _InitialValue_g_ and _XorOutput_g_ are now _std_logic_vector_ instead of _natural_
  - Reason: _std_logic_vector_ allows for values wider than 32 bits. Using the same interface types for _olo_base_crc_
    and _olo_base_prbs_ is easier to understand for users.

- Change default value for _UserTransactionSizeBits_g_ from 32 to 24 in _olo_axi_master_full_
  - Affected entities: _olo_axi_master_full_
  - Reason: Default values for _UserTransactionSizeBits_g_ and _AxiAddrWidth_g_ were incompatible (led to assertion
    failures)

### Bugfixes (Backward Compatible)

- Fix _olo_base_delay_cfg_ for power of 2 _MaxDelay_g_ values
  - Affected entities: _olo_base_delay_cfg_

- Remove default values 'Z' from _olo_intf_i2c_master_ ports because this led to synthesis errors with
  _Microchip Libero_
  - Affected entities: _olo_intf_i2c_master_

- Removed _In_Real_ port  from _olo_fix_from_real_ because not all tools accept it for synthesis, even if unused.
  - Affected entities: __olo_fix_from_real_

- Fix needless _olo_base_strobe_gen_ number range error and document rate limitations. Ranges are now actively checked
  by assertions.
  - Affected entities: __olo_base_strobe_gen_
  - Reported by: [fpgauserdude](https://github.com/fpgauserdude)

### Reporters

- [fpgauserdude](https://github.com/fpgauserdude)
- [tasgomes](https://github.com/tasgomes)

### Contributors

- [rbrglez](https://github.com/rbrglez)
- [LukiLeu](https://github.com/LukiLeu)

## 3.3.0

04-May-2025

### Added Features

- Various documentation improvements
- Added fixed-point mathematics support based on [en_cl_fix](https://github.com/enclustra/en_cl_fix)
  - Includes bit-true python models
  - Includes a [tutorial](./doc/tutorials/OloFixTutorial.md) for the fixed-point development flow
  - Entities added: _olo_fix_abs, olo_fix_add, olo_fix_addsub, olo_fix_compare, olo_fix_from_real, olo_fix_limit,_
    _olo_fix_mult, olo_fix_neg, olo_fix_pkg, olo_fix_resize, olo_fix_round, olo_fix_saturate, olo_fix_sim_checker,_
    _olo_fix_sim_stimuli, olo_fix_sub, olo_fix_to_real_

- Added AWS CI runner for synthesis
  - Executes reference design test builds
  - Executes fusesoc test builds

- Added support for VHDL_LS
  - Automatic generation of TOML file (see [HowTo](./doc/HowTo.md))
  - Allows advanced code-browsing in VSCode

### Backward Compatible Changes

- None

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- None

### Reporters

- [the-oeni](https://github.com/the-oeni)

### Contributors

- None

## 3.2.0

01-Apr-2025

### Added Features

- Added option to initialize RAM
  - Affected entities: _olo_base_ram_tdp_, _olo_base_ram_sdp_ and _olo_base_ram_sp_

### Backward Compatible Changes

- Various documentation improvements
  - Some of them reported by: [tasgomes](https://github.com/tasgomes), [rbrglez](https://github.com/rbrglez),
    [peteut](https://github.com/peteut), [rbrglez](https://github.com/rbrglez)
- Removal of various needless declarations
  - Contributed by: [the-oeni](https://github.com/the-oeni)

- Allow symbols width bigger than LFSR width in _olo_base_prbs_
  - Co-authored by: [hh44bbbbyy](https://github.com/hh44bbbbyy)

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fixed RAM inference with byte-enables for Quartus Prime Standard

  - Affected entities: _olo_base_ram_tdp_, _olo_base_ram_sdp_ and _olo_base_ram_sp_

- Fixed RAM inference for Gowin EDA:

  - Affected entities: _olo_base_ram_tdp_

- Fixed wrong wrong positive for assertions in _olo_axi_master_simple_

  - Only the assertion was changed, no synthesis relevant code was modified

  - Affected entites: _olo_axi_master_simple_, _olo_axi_master_full_

    Rreported by: [rbrglez](https://github.com/rbrglez)

### Reporters

- [tasgomes](https://github.com/tasgomes)
- [rbrglez](https://github.com/rbrglez)
- [peteut](https://github.com/peteut)
- [rbrglez](https://github.com/rbrglez)

### Contributors

- [the-oeni](https://github.com/the-oeni)
- [hh44bbbbyy](https://github.com/hh44bbbbyy)

## 3.1.0

27-Jan-2025

### Added Features

- Support for Gowin toolchain
  - Synthesis attributes
  - Script to import Open Logic
  - Tutorial

- Added more functions to _olo_base_pkg_logic_
  - Added _invertByteOrder()_
  - Added _greatestCommonFactor()_
  - Added _leastCommonMultiple()_

- Added _olo_base_wconv_m2n_
  - Arbitrary width converter (any input width to any output width)

- Added _olo_base_crc_
  - CRC calculation engine
  - Can calculate multiple input bits per clock cycle

### Backward Compatible Changes

- Timing optimization for _olo_base_fifo_async_
  - General timing optimization to reach higher clock frequencies
  - Added generic to select between optimization for latency or speed
  - Reported by: [svancau](https://github.com/svancau)

- Improved FuseSoC setup (#109)
  - Users can choose between local files or official releases
  - _open-logic:open-logic:..._ for  official release (downloaded from GitHub)
  - _open-logic:open-logic-dev:..._ for local files
  - Reported by: [rbrglez](https://github.com/rbrglez)

- Extracted attributes used by Open Logic into _olo_base_pkg_attribute_

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- None

### Reporters

- [svancau](https://github.com/svancau)
- [rbrglez](https://github.com/rbrglez)

### Contributors

- None

## 3.0.2

01-Dec-2024

### Added Features

- None

### Backward Compatible Changes

- Added synchronous assertion to _olo_base_reset_gen_ (#101)
  - Synchronous assertion is used for _AsyncResetOutput_g_=true

  - Number of synchronization stages is configurable through SyncStages_g

  - Reported by: [tasgomes](https://github.com/tasgomes)

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fix reset CDC in _olo_intf_clk_meas_ (#99)
  - Added proper reset CDC from _Clk_ to _ClkMeas_
  - Reported by: [tasgomes](https://github.com/tasgomes)

### Reporters

- [tasgomes](https://github.com/tasgomes)

### Contributors

- None

## 3.0.1

26-Nov-2024

### Added Features

- Addition of Markdown linter to ensure adherence to markdown conventions (#93)
  - See [Conventions](./doc/Conventions.md#documentation) for documentation about how to use it
  - Co-authored by: [gckoeppel](https://github.com/gckoeppel)

### Backward Compatible Changes

- Various documentation improvements
  - Some of them contribured by: [gckoeppel](https://github.com/gckoeppel), [Monish-VR](https://github.com/Monish-VR)

- Improve linter configuration
  - Workaround for procedures and functions without arguments was removed

- Improvements on VSCode integration

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fix _olo_axi_master_simple_ for _AxiAddrWidth_g_ < log2(_AxiMaxBeats_g_+1) (#87)
  - Reported by: [daielkraak](https://github.com/daielkraak)

### Reporters

- [daielkraak](https://github.com/daielkraak)
- [gckoeppel](https://github.com/gckoeppel)

### Contributors

- [gckoeppel](https://github.com/gckoeppel)
- [Monish-VR](https://github.com/Monish-VR)

## 3.0.0

28-Oct-2024

### Added Features

- Microchip Libero integration
  - Script to automatically import all _Open Logic_ features into a _Libero_ project
  - _Libero_ tutorial (see [LiberoTutorial](./doc/tutorials/LiberoTutorial.md))
- Addition of VSG linter to ensure adherence to coding conventions (#43)
  - See [HowTo](./doc/HowTo.md) for documentation about how to use it
  - Co-authored by: [patrick-studer](https://github.com/patrick-studer)

- VSCode integration of VSG linter and VUnit simulation
  - See [HowTo](./doc/HowTo.md) for documentation about how to use it

- Extension of CI workflow
  - Addition of VSG linting
  - Addition of job to aggregate all results and report them in the GitHub Pull-Request

### Backward Compatible Changes

- Various documentation improvements
- Addition of generic to configure number of synchronization stages in all clock-crossings.
  This allows satisfying very high MTBF requirements.
  - Modified entities: _olo_base_cc_..._ and _olo_base_fifo_async_

### Non Backward Compatible Changes

All entities are backward compatible. Non backward compatible changes were applied to packages only.

- Modifications to packages to follow coding conventions.
  - Affected entities: _olo_base_pkg_array, , _olo_axi_pkg_protocol_, _olo_intf_i2c_master_pkg_

- Removal of reducing logic functions from _olo_base_pkg_logic_ (#85)
  - The reducing logic functions from _ieee.std_logic_misc_ shall be used instead
  - Reported by: [andkae](https://github.com/andkae)

### Bugfixes (Backward Compatible)

- Fix heap-size issue for NVC simulator

### Reporters

- [andkae](https://github.com/andkae)
- [tasgomes](https://github.com/tasgomes)

### Contributors

- [patrick-studer](https://github.com/patrick-studer)

## 2.3.1

16-Oct-2024

### Added Features

- None

### Backward Compatible Changes

- None

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- **CRITICAL** - Fix wrong clock crossing in _olo_base_fifo_async_ (#79)
  - Reported by: [aleschx](https://github.com/aleschx)

### Reporters

- [aleschx](https://github.com/aleschx)
- [tasgomes](https://github.com/tasgomes)

### Contributors

- None

## 2.3.0

27-Sep-2024

### Added Features

- Implement synthesis attributes for Synplify based tools
  - Examples of Synplify based toolchains: Lattice ICECube, Microchip

- Setup of Github Sponsors profile for funding the project
- _olo_base_packet_fifo_
  - Store and forward packet FIFO
  - Allows to drop packets while writing them (even after some data was written)
  - Allows skipping and repeating packets when reading them

- _olo_intf_uart_
  - UART interface

- _olo_base_decode_firstbit_
  - Timing optimal first-bit decoder

- _olo_base_cam_
  - Content addressable memory

- _olo_base_strobe_gen_
  - Added fractional mode - dynamically extend/shorten period by one clock cycle to meet the requested average
    strobe frequency.

### Backward Compatible Changes

- Various documentation improvements
- _olo_intf_spi_slave_
  - Suppress needless MISO toggling at the end of a transaction (#68, reported by
    [betocool-prog](https://github.com/betocool-prog) )

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fixed documentation of _olo_intf_spi_slave_.
  - Maximum SCLK frequency is 8x lower than Clk frequency (not 6x)

### Credits

#### Reporters

- [betocool-prog](https://github.com/betocool-prog)

#### Contributors

- None

## 2.2.0

04-Sep-2024

### Added Features

- Support for NVC Simulator
  - NVC simulator can be started passing the argument "--nvc" to the run.py
  - Added NVC simulator to CI scripts
  - Co-authored by nickg
- Questa integration
  - Script to automatically compile all _Open Logic_ features in _Questa_
  - _Questa_ tutorial (VHDL and Verilog)
- Addition of _to01()_ functions to _olo_base_pkg_logic_
- _olo_intf_spi_slave_
  - SPI slave
- _olo_base_cc_handshake_
  - Clock crossing with fully Read/Valid handshake but without need for distributed RAM (in contrast to
    _olo_base_fifo_async_)

### Backward Compatible Changes

- Various documentation improvements
  - Clarification regarding omission of ID signals in _olo_axi_master_..._ (#50, contributed by
    [kuriousd](https://github.com/kuriousd) )
  - Remove duplicated _Ready_ signal from figures in Conventions (#54, reported by
    [tasgomes](https://github.com/tasgomes) )
- Various optimizations on the CI/CD infrastructure
- Reduction of the latency of _olo_base_cc_pulse_ by one clock cycle

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- None

### Credits

#### Reporters

- [tasgomes](https://github.com/tasgomes)

#### Contributors

- [nickg](https://github.com/nickg)
- [kuriousd](https://github.com/kuriousd)

## 2.1.0

30-Jul-2024

### Added Features

- Efinix Efinity integration
  - Script to automatically import all _Open Logic_ features into an _Efinity_ project
  - Addition of synthesis attributes for _Efinity_
  - _Efinity_ tutorial
- Added _FuseSoC_ package manager support
- _olo_intf_spi_master_
  - SPI master

### Backward Compatible Changes

- Various documentation improvements
- Various optimizations on the CI/CD infrastructure

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fixed sensitivity list in _olo_axi_master_simple_ (#41)
  - _M_Axi_RResp_ was missing
  - Credits to [kuriousd](https://github.com/kuriousd) for reporting
- Process scoped constraints _late_ for AMD Vivado
  - User constraints must be processed before scoped constraints, otherwise clocks are not known to scoped constraints

## Credits

### Reporters

- [kuriousd](https://github.com/kuriousd)

### Contributors

- None

## 2.0.0

06-Jul-2024

### Added Features

- Altera Quartus integration
  - Script to automatically import all _Open Logic_ features into a Quartus project
- Added tutorials
  - Vivado Verilog tutorial
  - Quartus VHDL tutorial
  - Quartus Verilog tutorial
- _olo_base_reset_gen_
  - Reset generator (and synchronizer)
- _olo_base_flowctrl_handler_
  - Allows to add flow-control (ready) around entities without flow-control (valid only)

### Backward Compatible Changes

- Various documentation improvements

### Non Backward Compatible Changes

- Removed _t_aslv_ (array of unconstrained std_logic_vector) from _olo_base_pkg_array_
  - Arrays of unconstrained types are not accepted by Quartus

### Bugfixes (Backward Compatible)

- None

## 1.2.0

27-Jun-2024

### Added Features

- AMD Vivado integration
  - Script to automatically import all _Open Logic_ features into a Vivado project
  - Vivado tutorial
- _olo_intf_clk_meas_
  - Measure the frequency of a clock signal (based on a clock with a known frequency)
- _olo_intf_debounce_
  - Debouncing for external signals (e.g. inputs from switches or buttons)

### Backward Compatible Changes

- Various documentation improvements
- Execute scoped constraint scripts in separate namespaces
  - This avoids unwanted interactions between the script through global variables

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Fix scoped constraints for _olo_intf_sync_
  - Incomplete input delays were reported before the fix
- Fix inconsistencies of _olo_intf_i2c_master_ generic default values compared to documentation
  - There was a mismatch for _CmdTimeout_g_
  - _ClkFrequency_g_ had a default value in the implementation before the change (which is wrong because the clock is
    specific to the design)

## 1.1.0

15-Jun-2024

### Added Features

- _olo_intf_i2c_master_
  - I2C master
  - Multi-Master and clock-stretching capable
- _olo_intf_sync_
  - Double stage synchronizer for asynchronous external signals
  - Includes scoped timing constraints
- _olo_axi_master_full_
  - AXI Master with support for unaligned and odd-sized transfers (other sizes than multiple of AXI words)

### Backward Compatible Changes

- Various documentation improvements
- Added _Rd_Last_ signal to _olo_axi_master_simple_ to simplify handling of read-data.
- _olo_base_wconv_n2xn_ now supports InWidth=OutWidth

### Non Backward Compatible Changes

- None

### Bugfixes (Backward Compatible)

- Change default _UserTransactionSizeBits_g_ in _olo_axi_master_simple_ to 24 bits
  - The combination of default values before was illegal
  - Backwards compatible because the default values had to be overwritten for successful compilation before the change
    anyways.
- Change default values of _AlmFullLevel_g_ and _AlmEmptyLevel_g_ to 0
  - Using another generic (_Depth_g_) as default value for generics is illegal.
  - Backwards compatible because the default values had to be overwritten for successful compilation before the change
    anyways.
- Fix _AxiDataWidth_g_ related assertions in _olo_axi_lite_slave_
  - Backwards compatible because the change only adds error messages for anyways illegal generics combinations

## 1.0.0

31-May-2024

First release

### Added Features

n/a

### Backward Compatible Changes

n/a

### Non Backward Compatible Changes

n/a

### Bugfixes (Backward Compatible)

n/a

## 0.x.x

All 0.x.x releases are considered early stage development and not documented in detail.
