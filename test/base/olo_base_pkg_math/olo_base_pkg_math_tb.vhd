---------------------------------------------------------------------------------------------------
-- Copyright (c) 2024 by Oliver Bruendler, Switzerland
-- Authors: Oliver Bruendler
---------------------------------------------------------------------------------------------------

---------------------------------------------------------------------------------------------------
-- Libraries
---------------------------------------------------------------------------------------------------
library ieee;
    use ieee.std_logic_1164.all;
    use ieee.numeric_std.all;
    use ieee.math_real.all;

library vunit_lib;
    context vunit_lib.vunit_context;

library olo;
    use olo.olo_base_pkg_math.all;
    use olo.olo_base_pkg_array.all;

---------------------------------------------------------------------------------------------------
-- Entity
---------------------------------------------------------------------------------------------------
-- vunit: run_all_in_same_sim
entity olo_base_pkg_math_tb is
    generic (
        runner_cfg     : string
    );
end entity;

architecture sim of olo_base_pkg_math_tb is

begin

    -----------------------------------------------------------------------------------------------
    -- TB Control
    -----------------------------------------------------------------------------------------------
    test_runner_watchdog(runner, 1 ms);

    p_control : process is
        variable StdlvA_v, StdlvB_v                 : std_logic_vector(2 downto 0);
        variable StrA_v                             : string(1 to 3) := "bla";
        variable StrB_v                             : string(1 to 5) := "blubb";
        variable UnsA_v, UnsB_v                     : unsigned(2 downto 0);
        variable RealArrA_v, RealArrB_v, RealArrC_v : RealArray_t(0 to 1);
        variable IntArr_v                           : IntegerArray_t(0 to 3);
        variable BoolArr_v                          : BoolArray_t(0 to 3);
        variable RealArr4_v, RealArr4B_v            : RealArray_t(0 to 3);
        variable Seed1_v                            : positive       := 1;
        variable Seed2_v                            : positive       := 2;
        variable Rand_v                             : real;
        variable Real_v                             : real;
        variable Exp_v                              : integer;
    begin
        test_runner_setup(runner, runner_cfg);

        wait for 1 ns;

        while test_suite loop

            if run("log2") then
                check_equal(log2(8), 3, "log2(8) wrong");
                check_equal(log2(5), 2, "log2(5) wrong");
                check_equal(log2(2), 1, "log2(2) wrong");
                check_equal(log2(1), 0, "log2(1) wrong");

            elsif run("log2ceil-int") then
                check_equal(log2ceil(8), 3, "log2ceil(8) wrong");
                check_equal(log2ceil(5), 3, "log2ceil(5) wrong");
                check_equal(log2ceil(2), 1, "log2ceil(2) wrong");
                check_equal(log2ceil(1), 0, "log2ceil(1) wrong");
                -- special case, returns zero to avoid errors when calculating bits for zero-lenth arrays
                check_equal(log2ceil(0), 0, "log2ceil(1) wrong");

            elsif run("log2ceil-int-large") then
                -- Arguments above 2**30 must not overflow
                check_equal(log2ceil(2**30), 30, "log2ceil(2**30) wrong");
                check_equal(log2ceil(2**30+1), 31, "log2ceil(2**30+1) wrong");
                check_equal(log2ceil(1500000001), 31, "log2ceil(1500000001) wrong");
                check_equal(log2ceil(integer'high), 31, "log2ceil(integer'high) wrong");

            elsif run("log2ceil-real") then
                check_equal(log2ceil(8.0), 3, "log2ceil(8.0) wrong");
                check_equal(log2ceil(5.0), 3, "log2ceil(5.0) wrong");
                check_equal(log2ceil(2.0), 1, "log2ceil(2.0) wrong");
                check_equal(log2ceil(1.0), 0, "log2ceil(1.0) wrong");
                -- special case, returns zero to avoid errors when calculating bits for zero-lenth arrays
                check_equal(log2ceil(0.0), 0, "log2ceil(1.0) wrong");

            elsif run("isPower2") then
                check_equal(isPower2(8), true,  "islog2(8) wrong");
                check_equal(isPower2(5), false, "islog2(5) wrong");
                check_equal(isPower2(2), true,  "islog2(2) wrong");
                check_equal(isPower2(1), true, "islog2(1) wrong");

            elsif run("greatestCommonFactor") then
                check_equal(greatestCommonFactor(9, 3), 3, "greatestCommonFactor(9, 3) wrong");
                check_equal(greatestCommonFactor(3, 9), 3, "greatestCommonFactor(3, 9) wrong");
                check_equal(greatestCommonFactor(8, 12), 4, "greatestCommonFactor(8, 12) wrong");
                check_equal(greatestCommonFactor(12, 8), 4, "greatestCommonFactor(12, 8) wrong");
                check_equal(greatestCommonFactor(3, 5), 1, "greatestCommonFactor(3, 5) wrong");
                check_equal(greatestCommonFactor(1, 5), 1, "greatestCommonFactor(0, 5) wrong");
                check_equal(greatestCommonFactor(5, 1), 1, "greatestCommonFactor(5, 0) wrong");

            elsif run("leastCommonMultiple") then
                check_equal(leastCommonMultiple(9, 3), 9, "leastCommonMultiple(9, 3) wrong");
                check_equal(leastCommonMultiple(3, 9), 9, "leastCommonMultiple(3, 9) wrong");
                check_equal(leastCommonMultiple(8, 12), 24, "leastCommonMultiple(8, 12) wrong");
                check_equal(leastCommonMultiple(7, 5), 35, "leastCommonMultiple(7, 5) wrong");
                check_equal(leastCommonMultiple(3, 5), 15, "leastCommonMultiple(3, 5) wrong");
                check_equal(leastCommonMultiple(1, 5), 5, "leastCommonMultiple(0, 5) wrong");
                check_equal(leastCommonMultiple(5, 1), 5, "leastCommonMultiple(5, 0) wrong");

            elsif run("max-integer") then
                check_equal(max(3,4), 4,    "max(3,4) wrong");
                check_equal(max(4,3), 4,    "max(3,4) wrong");
                check_equal(max(-4,3), 3,   "max(3,4) wrong");
                check_equal(max(3,-4), 3,   "max(3,4) wrong");

            elsif run("max-real") then
                check_equal(max(3.0,4.0), 4.0,    "max(3.0,4.0) wrong");
                check_equal(max(4.0,3.0), 4.0,    "max(4.0,3.0) wrong");
                check_equal(max(-4.0,3.0), 3.0,   "max(-4.0,3.0)wrong");
                check_equal(max(3.0,-4.0), 3.0,   "max(3.0,-4.0) wrong");
                check_equal(max(1.2,1.3), 1.3,    "max(1.2,1.3) wrong");

            elsif run("min-integer") then
                check_equal(olo.olo_base_pkg_math.min(3,4), 3,    "min(3,4) wrong");
                check_equal(olo.olo_base_pkg_math.min(4,3), 3,    "min(3,4) wrong");
                check_equal(olo.olo_base_pkg_math.min(-4,3), -4,  "min(3,4) wrong");
                check_equal(olo.olo_base_pkg_math.min(3,-4), -4,  "min(3,4) wrong");

            elsif run("min-real") then
                check_equal(olo.olo_base_pkg_math.min(3.0,4.0), 3.0,    "min(3.0,4.0) wrong");
                check_equal(olo.olo_base_pkg_math.min(4.0,3.0), 3.0,    "min(4.0,3.0) wrong");
                check_equal(olo.olo_base_pkg_math.min(-4.0,3.0), -4.0,  "min(-4.0,3.0)wrong");
                check_equal(olo.olo_base_pkg_math.min(3.0,-4.0), -4.0,  "min(3.0,-4.0) wrong");
                check_equal(olo.olo_base_pkg_math.min(1.2,1.3), 1.2,    "min(1.2,1.3) wrong");

            elsif run("choose-bool") then
                check_equal(choose(true, true, false), true,    "choose(true, true, false)");
                check_equal(choose(true, false, true), false,   "choose(true, false, true)");
                check_equal(choose(false, true, false), false,  "choose(false, true, false)");
                check_equal(choose(false, false, true), true,   "choose(false, false, true)");

            elsif run("choose-std_logic") then
                check_equal(choose(true, '1', '0'), '1',     "choose(true, '1'', '0')");
                check_equal(choose(true, '0', '1'), '0',     "choose(true, '0'', '1')");
                check_equal(choose(false, '1', '0'), '0',    "choose(false, '1', '0')");
                check_equal(choose(false,  '0', '1'), '1',   "choose(false,  '0', '1')");

            elsif run("choose-std_logic_vector") then
                StdlvA_v := "000";
                StdlvB_v := "111";
                check_equal(choose(true, StdlvA_v, StdlvB_v), StdlvA_v,   "choose(true, 000, 111)");
                check_equal(choose(false, StdlvA_v, StdlvB_v), StdlvB_v,  "choose(false, 000, 111)");

            elsif run("choose-integer") then
                check_equal(choose(true, 2, 3), 2,   "choose(true, 2, 3)");
                check_equal(choose(false, 2, 3), 3,  "choose(false, 2, 3)");

            elsif run("choose-real") then
                check_equal(choose(true, 2.0, 3.0), 2.0,   "choose(true, 2.0, 3.0)");
                check_equal(choose(false, 2.0, 3.0), 3.0,  "choose(false, 2.0, 3.0)");

            elsif run("choose-string") then
                check_equal(choose(true, StrA_v, StrB_v), StrA_v,     "choose(true, bla, blubb)");
                check_equal(choose(false, StrA_v, StrB_v), StrB_v,    "choose(false, bla, blubb)");

            elsif run("choose-unsigned") then
                UnsA_v := "000";
                UnsB_v := "111";
                check_equal(choose(true, UnsA_v, UnsB_v), UnsA_v,    "choose(true, UnsA_v, UnsB_v)");
                check_equal(choose(false, UnsA_v, UnsB_v), UnsB_v,   "choose(false, UnsA_v, UnsB_v)");

            elsif run("choose-RealArray_t") then
                RealArrA_v := (0.1,
                               0.2);
                RealArrB_v := (2.0,
                               3.0);
                RealArrC_v := choose(true, RealArrA_v, RealArrB_v);
                check_equal(RealArrC_v(0), RealArrA_v(0),    "choose(true, RealArrA_v, RealArrB_v)");
                RealArrC_v := choose(false, RealArrA_v, RealArrB_v);
                check_equal(RealArrC_v(0), RealArrB_v(0),   "choose(false, RealArrA_v, RealArrB_v)");

            elsif run("count-IntegerArray_t") then
                IntArr_v := (1,
                             2,
                             3,
                             2);
                check_equal(count(IntArr_v, 2), 2,    "count -> 2");
                check_equal(count(IntArr_v, 3), 1,    "count -> 3");

            elsif run("count-BoolArray_t") then
                BoolArr_v := (true,
                              false,
                              true,
                              true);
                check_equal(count(BoolArr_v, true), 3,    "count -> true");
                check_equal(count(BoolArr_v, false), 1,   "count -> false");

            elsif run("count-std_logic_vector") then
                StdlvA_v := "010";
                check_equal(count(StdlvA_v, '1'), 1,    "count -> '1''");
                check_equal(count(StdlvA_v, '0'), 2,    "count -> '0'");

            elsif run("toUslv") then
                check_equal(toUslv(3, 4), std_logic_vector(to_unsigned(3, 4)),    "toUslv(3, 4)");

            elsif run("toSslv") then
                check_equal(toSslv(3, 4), std_logic_vector(to_unsigned(3, 4)),  "toSslv(3, 4)");
                check_equal(toSslv(-2, 5), std_logic_vector(to_signed(-2, 5)),  "toSslv(-2, 5)");

            elsif run("toStdl") then
                check_equal(toStdl(1), '1', "toStdl(1)");
                check_equal(toStdl(0), '0', "toStdl(0)");

            elsif run("fromUslv") then
                StdlvA_v := "010";
                check_equal(fromUslv(StdlvA_v), 2,    "fromUslv(010)");

            elsif run("fromSslv") then
                StdlvA_v := "010";
                check_equal(fromSslv(StdlvA_v), 2,    "fromSslv(010)");
                StdlvA_v := "110";
                check_equal(fromSslv(StdlvA_v), -2,   "fromSslv(110)");

            elsif run("fromStdl") then
                check_equal(fromStdl('0'), 0, "fromStdl('0')");
                check_equal(fromStdl('1'), 1, "fromStdl('1')");

            elsif run("fromString-real") then
                check_equal(fromString("2 "), 2.0,            "fromString(2 )", 0.001e-6);
                check_equal(fromString("2"), 2.0,             "fromString(2)", 0.001e-6);
                check_equal(fromString("1.0"), 1.0,           "fromString(1.0)", 0.001e-6);
                check_equal(fromString(" 1.1"), 1.1,          "fromString( 1.1)", 0.001e-6);
                check_equal(fromString("+0.1"), +0.1,         "fromString(+0.1)", 0.001e-6);
                check_equal(fromString("-0.1"), -0.1,         "fromString(-0.1)", 0.001e-6);
                check_equal(fromString("+12.2"), +12.2,       "fromString(+12.2)", 0.001e-6);
                check_equal(fromString("-13.3"), -13.3,       "fromString(-13.3)", 0.001e-6);
                check_equal(fromString("-13.3e2"), -13.3e2,   "fromString(-13.3e2)", 0.001e-6);
                check_equal(fromString("12.2E-3"), 12.2E-3,   "fromString(12.2E-3)", 0.001e-6);

            elsif run("fromString-real-precision") then
                -- Correctly rounded (exact) for up to 15 significant digits and decimal exponents within +/-22
                check_equal(fromString("0.1"), 0.1, "exact 0.1", 0.0);
                check_equal(fromString(".5"), 0.5, "exact .5", 0.0);
                check_equal(fromString("  +7"), 7.0, "exact +7", 0.0);
                check_equal(fromString("1e3"), 1000.0, "exact 1e3", 0.0);
                check_equal(fromString("1.5E+2"), 150.0, "exact 1.5E+2", 0.0);
                check_equal(fromString("0"), 0.0, "exact 0", 0.0);
                check_equal(fromString("-0.000"), 0.0, "exact -0.000", 0.0);
                check_equal(fromString("4294967296.5"), 2.0**32 + 0.5, "exact 2**32+0.5", 0.0);
                check_equal(fromString("0.000000000000000000000000000000000000000000000000001e+50"), 0.1, "shifted 0.1", 0.0);
                -- More than 17 digits (only the first 17 digits are evaluated), the result is within a few LSBs
                check_equal(fromString("-0.0012964308261871337890625"), -87002.0 / 2.0**26, "26 bit fraction",
                            87002.0 / 2.0**26 * 1.0e-15);
                check_equal(fromString("0.007812499999999999132638262011596452794037759304046630859375"),
                            (2.0**53 - 1.0) * 2.0**(-60), "53 bit fraction", 2.0**(-7) * 1.0e-15);
                check_equal(fromString("20370359763344860862684456884093781610514683936659362506361404493543812997633367" &
                                       "06183397376"),
                            2.0**300, "2**300", 2.0**300 * 1.0e-15);
                check_equal(fromString("9007199254740993." & (1 to 784 => '0') & "1"), 2.0**53, "many digits", 0.0);
                -- Range limits (magnitudes < 1e-100 return zero)
                check_equal(fromString("1.0e-100") / 1.0e-100, 1.0, "1.0e-100", 1.0e-15);
                check_equal(fromString("-9.9e99") / 9.9e99, -1.0, "-9.9e99", 1.0e-15);
                check_equal(fromString("9.9e-101"), 0.0, "too small", 0.0);
                check_equal(fromString("1.0e-500"), 0.0, "much too small", 0.0);

            elsif run("fromString-real-overflow") then
                -- Values with a magnitude >= 1e100 are saturated (and an error is reported, the test runs with
                -- vhdl_assert_stop_level = failure)
                check_equal(fromString("1.0e400"), real'high, "overflow exponent", 0.0);
                check_equal(fromString("-1.0e400"), real'low, "overflow exponent negative", 0.0);
                check_equal(fromString("1.0e100"), real'high, "overflow 1e100", 0.0);
                check_equal(fromString("-99999999999999999999" & (1 to 81 => '0')), real'low, "overflow digits", 0.0);
                check_equal(fromString("1.7976931348623159e308"), real'high, "overflow 2**1024", 0.0);
                check_equal(fromString("1" & (1 to 805 => '0')), real'high, "overflow many digits", 0.0);

            elsif run("toString-real") then
                check_equal(toString(0.0), "0.0", "toString(0.0)");
                check_equal(toString(3.0), "3.0e0", "toString(3.0)");
                check_equal(toString(-0.5), "-5.0e-1", "toString(-0.5)");
                check_equal(toString(0.1), "1.0e-1", "toString(0.1)");
                check_equal(toString(123.4), "1.2339999999999999e2", "toString(123.4)");
                check_equal(toString(2.0**60), "1.152921504606847e18", "toString(2**60)");
                check_equal(toString(-87002.0 / 2.0**26), "-1.2964308261871337e-3", "toString(26 bit fraction)");
                -- For decimal exponents beyond +/-22 the last digit is tool dependent (10.0**e is not exact)
                Real_v := fromString(toString(1.0e99));
                check_equal(Real_v / 1.0e99, 1.0, "toString(1.0e99)", 1.0e-15);
                Real_v := fromString(toString(1.0e-79));
                check_equal(Real_v / 1.0e-79, 1.0, "toString(1.0e-79)", 1.0e-15);
                -- Value where the decade is corrected after log10
                check_equal(toString(1.0e-21), "9.9999999999999982e-22", "toString(1.0e-21)");
                -- Out of the supported range (|value| < 1e100): smaller values are zero, larger values use real'image()
                -- and report an error (the test runs with vhdl_assert_stop_level = failure)
                check_equal(toString(-9.9e-101), "0.0", "toString(-9.9e-101)");
                check_equal(toString(1.0e100), real'image(1.0e100), "toString(1.0e100)");
                check_equal(toString(0.5531927169398207), "5.531927169398207e-1", "toString(0.5531927169398207)");

            elsif run("toString-fromString-roundtrip") then

                -- Random doubles (53 bit mantissa, full supported range) must survive the round trip within a few LSBs
                for i in 0 to 999 loop
                    uniform(Seed1_v, Seed2_v, Rand_v);
                    Real_v := floor(Rand_v * 2.0**26) * 2.0**27;
                    uniform(Seed1_v, Seed2_v, Rand_v);
                    Real_v := Real_v + floor(Rand_v * 2.0**27);
                    uniform(Seed1_v, Seed2_v, Rand_v);
                    Exp_v  := integer(floor(Rand_v * 659.0)) - 380; -- 2**-327 ... 2**332
                    if Exp_v >= 0 then
                        Real_v := Real_v * 2.0**Exp_v;
                    else
                        Real_v := Real_v / 2.0**(-Exp_v);
                    end if;
                    uniform(Seed1_v, Seed2_v, Rand_v);
                    if Rand_v < 0.5 then
                        Real_v := -Real_v;
                    end if;
                    check_equal(fromString(toString(Real_v)), Real_v, "round-trip " & toString(Real_v),
                                abs(Real_v) * 2.0e-15);
                end loop;

            elsif run("toString-fromString-fixed-point") then

                -- Fixed-point values (up to 51 bits incl. sign) are recovered exactly after quantization to their format
                for i in 0 to 999 loop
                    uniform(Seed1_v, Seed2_v, Rand_v);
                    Real_v := floor(Rand_v * 2.0**24) * 2.0**26;
                    uniform(Seed1_v, Seed2_v, Rand_v);
                    Real_v := Real_v + floor(Rand_v * 2.0**26);
                    uniform(Seed1_v, Seed2_v, Rand_v);
                    Exp_v  := integer(floor(Rand_v * 61.0)); -- fractional bits
                    Real_v := Real_v / 2.0**Exp_v;
                    check_true(abs(fromString(toString(Real_v)) - Real_v) < 2.0**(-Exp_v - 1),
                               "fixed-point round-trip " & toString(Real_v));
                end loop;

            elsif run("fromString-RealArray_t") then
                RealArrA_v := fromString("0.1, -0.3e-2");
                check_equal(RealArrA_v(0), 0.1,           "fromString(RealArray_t) - 0", 0.001e-6);
                check_equal(RealArrA_v(1), -0.3e-2,       "fromString(RealArray_t) - 1", 0.001e-6);
                RealArrA_v := fromString("0.1,");
                check_equal(RealArrA_v(1), 0.0,       "fromString(RealArray_t) - 2a", 0.001e-6); -- empty last array element is interpreted as zero
                check_equal(RealArrA_v(0), 0.1,       "fromString(RealArray_t) - 2b", 0.001e-6);

            elsif run("toString-RealArray_t") then
                -- Empty array
                check_equal("", toString(RealArrA_v(0 to -1)), "toString - empty array");
                -- Single element
                RealArrB_v(0 to 0) := fromString(toString(RealArrA_v(0 to 0)));
                check_equal(RealArrB_v(0), RealArrA_v(0), "toString - single element", 0.001e-6);
                -- Round-trip must reproduce the input (toString is the inverse of fromString)
                RealArrA_v := (0.1,
                               -0.3e-2);
                RealArrB_v := fromString(toString(RealArrA_v));
                check_equal(RealArrB_v(0), RealArrA_v(0), "toString round-trip 2 - 0", 0.001e-6);
                check_equal(RealArrB_v(1), RealArrA_v(1), "toString round-trip 2 - 1", 0.001e-6);
                -- Larger array including zero, negative and large-magnitude values
                RealArr4_v  := (1.25,
                                -2.5,
                                0.0,
                                123.4);
                RealArr4B_v := fromString(toString(RealArr4_v));

                for k in RealArr4_v'range loop
                    check_equal(RealArr4B_v(k), RealArr4_v(k), "toString round-trip 4 - " & integer'image(k), 0.001e-6);
                end loop;

            elsif run("maxArray-int") then
                -- Empty array returns zero
                check_equal(maxArray(IntArr_v(0 to -1)), 0, "maxArray(empty)");
                IntArr_v := (1,
                             -3,
                             4,
                             2);
                check_equal(maxArray(IntArr_v), 4, "maxArray(IntArr_v)");
                -- All negative
                IntArr_v := (-5,
                             -2,
                             -9,
                             -7);
                check_equal(maxArray(IntArr_v), -2, "maxArray(IntArr_v) all negative");

            elsif run("maxArray-real") then
                -- Empty array returns zero
                check_equal(maxArray(RealArr4_v(0 to -1)), 0.0, "maxArray(empty)", 0.0);
                RealArr4_v := (0.1,
                               -0.3,
                               1.4,
                               0.2);
                check_equal(maxArray(RealArr4_v), 1.4, "maxArray(RealArr4_v)");
                -- All negative
                RealArr4_v := (-0.5,
                               -0.25,
                               -0.75,
                               -1.0);
                check_equal(maxArray(RealArr4_v), -0.25, "maxArray(RealArr4_v) all negative");

            elsif run("minArray-int") then
                -- Empty array returns zero
                check_equal(minArray(IntArr_v(0 to -1)), 0, "minArray(empty)");
                IntArr_v := (1,
                             -3,
                             4,
                             2);
                check_equal(minArray(IntArr_v), -3, "minArray(IntArr_v)");
                -- All positive
                IntArr_v := (3,
                             7,
                             5,
                             4);
                check_equal(minArray(IntArr_v), 3, "minArray(IntArr_v) all positive");

            elsif run("minArray-real") then
                -- Empty array returns zero
                check_equal(minArray(RealArr4_v(0 to -1)), 0.0, "minArray(empty)", 0.0);
                RealArr4_v := (0.1,
                               -0.3,
                               1.4,
                               0.2);
                check_equal(minArray(RealArr4_v), -0.3, "minArray(RealArr4_v)");
                -- All positive
                RealArr4_v := (1.5,
                               0.25,
                               2.0,
                               0.5);
                check_equal(minArray(RealArr4_v), 0.25, "minArray(RealArr4_v) all positive");

            end if;
        end loop;

        wait for 1 ns;

        -- TB done
        test_runner_cleanup(runner);
    end process;

end architecture;
