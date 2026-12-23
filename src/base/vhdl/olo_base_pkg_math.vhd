---------------------------------------------------------------------------------------------------
-- Copyright (c) 2018 by Paul Scherrer Institute, Switzerland
-- Copyright (c) 2024 by Oliver Bruendler
-- Authors: Oliver Bruendler, Benoit Stef
---------------------------------------------------------------------------------------------------

---------------------------------------------------------------------------------------------------
-- Description
---------------------------------------------------------------------------------------------------
-- Package containing mathematchis functions
--
-- Documentation:
-- https://github.com/open-logic/open-logic/blob/main/doc/base/olo_base_pkg_math.md
--
-- Note: The link points to the documentation of the latest release. If you
--       use an older version, the documentation might not match the code.

---------------------------------------------------------------------------------------------------
-- Libraries
---------------------------------------------------------------------------------------------------
library ieee;
    use ieee.std_logic_1164.all;
    use ieee.numeric_std.all;
    use ieee.math_real.all;

library work;
    use work.olo_base_pkg_array.all;

---------------------------------------------------------------------------------------------------
-- Package Header
---------------------------------------------------------------------------------------------------
package olo_base_pkg_math is

    function log2 (arg : in natural) return natural;

    function log2ceil (arg : in natural) return natural;

    function log2ceil (arg : in real) return natural;

    function isPower2 (arg : in natural) return boolean;

    function greatestCommonFactor (
        a : in positive;
        b : in positive) return positive;

    function leastCommonMultiple (
        a : in positive;
        b : in positive) return positive;

    function max (
        a : in integer;
        b : in integer) return integer;

    function min (
        a : in integer;
        b : in integer) return integer;

    function max (
        a : in real;
        b : in real) return real;

    function min (
        a : in real;
        b : in real) return real;

    -- choose t if s=true else f
    function choose (
        s : in boolean;
        t : in std_logic;
        f : in std_logic) return std_logic;

    function choose (
        s : in boolean;
        t : in std_logic_vector;
        f : in std_logic_vector) return std_logic_vector;

    function choose (
        s : in boolean;
        t : in integer;
        f : in integer) return integer;

    function choose (
        s : in boolean;
        t : in string;
        f : in string) return string;

    function choose (
        s : in boolean;
        t : in real;
        f : in real) return real;

    function choose (
        s : in boolean;
        t : in unsigned;
        f : in unsigned) return unsigned;

    function choose (
        s : in boolean;
        t : in boolean;
        f : in boolean) return boolean;

    function choose (
        s : in boolean;
        t : in RealArray_t;
        f : in RealArray_t) return RealArray_t;

    -- count occurence of a value inside an array
    function count (
        a : in IntegerArray_t;
        v : in integer) return integer;

    function count (
        a : in BoolArray_t;
        v : in boolean) return integer;

    function count (
        a : in std_logic_vector;
        v : in std_logic) return integer;

    -- conversion function int to slv
    function toUslv (
        input : integer;
        len   : integer) return std_logic_vector;

    function toSslv (
        input : integer;
        len   : integer) return std_logic_vector;

    function toStdl (input : integer range 0 to 1) return std_logic;

    -- conversion function slv to int
    function fromUslv (input : std_logic_vector) return integer;

    function fromSslv (input : std_logic_vector) return integer;

    function fromStdl (input : std_logic) return integer;

    -- convert string to real (supported range: 1e-100 <= |value| < 1e100)
    function fromString (input : string) return real;

    -- convert string  to real array
    function fromString (input : string) return RealArray_t;

    -- convert real to a string with 17 significant digits (inverse of fromString, same range)
    function toString (input : real) return string;

    -- convert real array to a comma-separated string (inverse of fromString)
    function toString (input : RealArray_t) return string;

    -- get max/min from array type interger /real
    function maxArray (a : in IntegerArray_t) return integer;

    function maxArray (a : in RealArray_t) return real;

    function minArray (a : in IntegerArray_t) return integer;

    function minArray (a : in RealArray_t) return real;

end package;

---------------------------------------------------------------------------------------------------
-- Package Body
---------------------------------------------------------------------------------------------------
package body olo_base_pkg_math is

    -- *************************************************************************
    -- Helpers
    -- *************************************************************************
    -- Coun the number of elements in a array string (separated by ",")
    function countCommaSepElems (input : string) return natural is
        variable Count_v : natural := 1;
        variable Idx_v   : integer := input'low;
    begin

        -- loop through all characters
        while Idx_v <= input'high loop
            if input(Idx_v) = ',' then
                Count_v := Count_v + 1;
            end if;
            Idx_v := Idx_v + 1;
        end loop;

        return Count_v;
    end function;

    -- *************************************************************************
    -- Public Functions
    -- *************************************************************************

    -- *** Log2 integer ***
    function log2 (arg : in natural) return natural is
        variable ArgShift_v : natural := arg;
        variable Log2_v     : natural := 0;
    begin

        -- Calculate log2
        while ArgShift_v > 1 loop
            ArgShift_v := ArgShift_v / 2;
            Log2_v     := Log2_v + 1;
        end loop;

        return Log2_v;
    end function;

    -- *** Log2Ceil integer ***
    function log2ceil (arg : in natural) return natural is
    begin
        -- Special cases: log2ceil(0) = log2ceil(1) = 0
        if arg <= 1 then
            return 0;
        end if;
        -- Avoid arg*2 which overflows for arg > 2**30
        return log2(arg - 1) + 1;
    end function;

    -- *** Log2Ceil real ***
    function log2ceil (arg : in real) return natural is
        variable v        : real    := arg;
        variable Result_v : natural := 0;
    begin

        -- Calculat elog2
        while v > 1.0 loop
            v        := v / 2.0;
            Result_v := Result_v + 1;
        end loop;

        return Result_v;
    end function;

    -- *** isPower2 ***
    function isPower2 (arg : in natural) return boolean is
    begin
        if log2(arg) = log2ceil(arg) then
            return true;
        else
            return false;
        end if;
    end function;

    -- *** GreatestCommonFactor ***
    function greatestCommonFactor (
        a : in positive;
        b : in positive) return positive is
        variable Gcd_v : positive := min(a, b);
    begin

        while Gcd_v > 1 loop
            if a mod Gcd_v = 0 and b mod Gcd_v = 0 then
                return Gcd_v;
            end if;
            Gcd_v := Gcd_v - 1;
        end loop;

        return Gcd_v;
    end function;

    -- *** leastCommonMultiple ***
    function leastCommonMultiple (
        a : in positive;
        b : in positive) return positive is
    begin
        return a * b / greatestCommonFactor(a, b);
    end function;

    -- *** Max ***
    function max (
        a : in integer;
        b : in integer) return integer is
    begin
        if a > b then
            return a;
        else
            return b;
        end if;
    end function;

    function max (
        a : in real;
        b : in real) return real is
    begin
        if a > b then
            return a;
        else
            return b;
        end if;
    end function;

    -- *** Min ***
    function min (
        a : in integer;
        b : in integer) return integer is
    begin
        if a > b then
            return b;
        else
            return a;
        end if;
    end function;

    function min (
        a : in real;
        b : in real) return real is
    begin
        if a > b then
            return b;
        else
            return a;
        end if;
    end function;

    -- *** Choose (std_logic) ***
    function choose (
        s : in boolean;
        t : in std_logic;
        f : in std_logic) return std_logic is
    begin
        if s then
            return t;
        else
            return f;
        end if;
    end function;

    -- *** Choose (std_logic_vector) ***
    function choose (
        s : in boolean;
        t : in std_logic_vector;
        f : in std_logic_vector) return std_logic_vector is
    begin
        if s then
            return t;
        else
            return f;
        end if;
    end function;

    -- *** Choose (integer) ***
    function choose (
        s : in boolean;
        t : in integer;
        f : in integer) return integer is
    begin
        if s then
            return t;
        else
            return f;
        end if;
    end function;

    -- *** Choose (string) ***
    function choose (
        s : in boolean;
        t : in string;
        f : in string) return string is
    begin
        if s then
            return t;
        else
            return f;
        end if;
    end function;

    -- *** Choose (real) ***
    function choose (
        s : in boolean;
        t : in real;
        f : in real) return real is
    begin
        if s then
            return t;
        else
            return f;
        end if;
    end function;

    -- *** Choose (unsigned) ***
    function choose (
        s : in boolean;
        t : in unsigned;
        f : in unsigned) return unsigned is
    begin
        if s then
            return t;
        else
            return f;
        end if;
    end function;

    -- *** Choose (boolean) ***
    function choose (
        s : in boolean;
        t : in boolean;
        f : in boolean) return boolean is
    begin
        if s then
            return t;
        else
            return f;
        end if;
    end function;

    -- *** Choose (RealArray_t) ***
    function choose (
        s : in boolean;
        t : in RealArray_t;
        f : in RealArray_t) return RealArray_t is
    begin
        if s then
            return t;
        else
            return f;
        end if;
    end function;

    -- *** count (integer) ***
    function count (
        a : in IntegerArray_t;
        v : in integer) return integer is
        variable Cnt_v : integer := 0;
    begin

        -- Count number of ocurrences
        for idx in a'low to a'high loop
            if a(idx) = v then
                Cnt_v := Cnt_v + 1;
            end if;
        end loop;

        return Cnt_v;
    end function;

    -- *** count (bool) ***
    function count (
        a : in BoolArray_t;
        v : in boolean) return integer is
        variable Cnt_v : integer := 0;
    begin

        -- Count number of ocurrences
        for idx in a'low to a'high loop
            if a(idx) = v then
                Cnt_v := Cnt_v + 1;
            end if;
        end loop;

        return Cnt_v;
    end function;

    -- *** count (std_logic) ***
    function count (
        a : in std_logic_vector;
        v : in std_logic) return integer is
        variable Cnt_v : integer := 0;
    begin

        -- Count number of ocurrences
        for idx in a'low to a'high loop
            if a(idx) = v then
                Cnt_v := Cnt_v + 1;
            end if;
        end loop;

        return Cnt_v;
    end function;

    -- *** integer to unsigned slv  ***
    function toUslv (
        input : integer;
        len   : integer) return std_logic_vector is
    begin
        return std_logic_vector(to_unsigned(input, len));
    end function;

    -- *** integer to signed slv  ***
    function toSslv (
        input : integer;
        len   : integer) return std_logic_vector is
    begin
        return std_logic_vector(to_signed(input, len));
    end function;

    -- *** integer to stdl ***
    function toStdl (input : integer range 0 to 1) return std_logic is
    begin
        if input = 1 then
            return '1';
        else
            return '0';
        end if;
    end function;

    -- *** integer from unsigned slv  ***
    function fromUslv (input : std_logic_vector) return integer is
    begin
        return to_integer(unsigned(input));
    end function;

    -- *** integer from signed slv  ***
    function fromSslv (input : std_logic_vector) return integer is
    begin
        return to_integer(signed(input));
    end function;

    -- *** integer from stdl ***
    function fromStdl (input : std_logic) return integer is
    begin
        -- synthesis translate_off
        assert input = '0' or input = '1'
            -- errorMessage() cannot be used to avoid cyclic dependency between olo_base_pkg_math and olo_base_pkg_string
            report "olo_base_pkg_math.fromStdl(): Illegal argument"
            severity error;
        -- synthesis translate_on
        if input = '0' then
            return 0;
        else
            return 1;
        end if;
    end function;

    -- convert string to real
    -- The 17 most significant digits are evaluated (more digits do not add information for a double). The result is
    -- correctly rounded if the value is an integer of up to 15 digits times 10**E with |E| <= 22, otherwise it is
    -- within a few LSBs. Supported range: 1e-100 <= |value| < 1e100. Smaller values return zero, larger values saturate.
    function fromString (input : string) return real is
        constant Nbsp_c   : character := character'val(160);
        variable Idx_v    : integer   := input'low;
        variable IsNeg_v  : boolean   := false;
        variable Mant_v   : real      := 0.0;   -- Significant digits as integer
        variable Digits_v : natural   := 0;     -- Number of significant digits in Mant_v
        variable Exp10_v  : integer   := 0;     -- Value = Mant_v * 10**Exp10_v
        variable Exp_v    : integer   := 0;
        variable ExpNeg_v : boolean   := false;
        variable Msd_v    : integer;            -- Decimal exponent of the most significant digit
        variable Abs_v    : real      := 0.0;
    begin

        -- skip leading white-spaces (space, non-breaking space or horizontal tab)
        while (Idx_v <= input'high) and (input(Idx_v) = ' ' or input(Idx_v) = Nbsp_c or input(Idx_v) = HT) loop
            Idx_v := Idx_v + 1;
        end loop;

        -- Check sign
        if (Idx_v <= input'high) and ((input(Idx_v) = '-') or (input(Idx_v) = '+')) then
            IsNeg_v := (input(Idx_v) = '-');
            Idx_v   := Idx_v + 1;
        end if;

        -- Parse Integer (digits beyond the 17th only increase the exponent)
        while (Idx_v <= input'high) and (input(Idx_v) <= '9') and (input(Idx_v) >= '0') loop
            if Digits_v < 17 then
                Mant_v := Mant_v * 10.0 + real(character'pos(input(Idx_v)) - character'pos('0'));
                if Mant_v > 0.0 then
                    Digits_v := Digits_v + 1;
                end if;
            else
                Exp10_v := Exp10_v + 1;
            end if;
            Idx_v := Idx_v + 1;
        end loop;

        -- Check decimal point
        if (Idx_v <= input'high) then
            if input(Idx_v) = '.' then
                Idx_v := Idx_v + 1;

                -- Parse Fractional (digits beyond the 17th are ignored)
                while (Idx_v <= input'high) and (input(Idx_v) <= '9') and (input(Idx_v) >= '0') loop
                    if Digits_v < 17 then
                        Mant_v  := Mant_v * 10.0 + real(character'pos(input(Idx_v)) - character'pos('0'));
                        Exp10_v := Exp10_v - 1;
                        if Mant_v > 0.0 then
                            Digits_v := Digits_v + 1;
                        end if;
                    end if;
                    Idx_v := Idx_v + 1;
                end loop;

            end if;
        end if;

        -- Check exponent
        if (Idx_v <= input'high) then
            if (input(Idx_v) = 'E') or (input(Idx_v) = 'e') then
                Idx_v := Idx_v + 1;
                -- Check sign
                if (Idx_v <= input'high) and ((input(Idx_v) = '-') or (input(Idx_v) = '+')) then
                    ExpNeg_v := (input(Idx_v) = '-');
                    Idx_v    := Idx_v + 1;
                end if;

                -- Parse Integer
                while (Idx_v <= input'high) and (input(Idx_v) <= '9') and (input(Idx_v) >= '0') loop
                    Exp_v := Exp_v * 10 + (character'pos(input(Idx_v)) - character'pos('0'));
                    Idx_v := Idx_v + 1;
                end loop;

                -- Handle negative exponent
                if ExpNeg_v then
                    Exp_v := -Exp_v;
                end if;
            end if;
        end if;

        -- Calculate value (10**Exp10_v is exact for |Exp10_v| <= 22, i.e. the result is correctly rounded)
        Exp10_v := Exp10_v + Exp_v;
        Msd_v   := Digits_v - 1 + Exp10_v;
        if Mant_v = 0.0 or Msd_v < -100 then
            Abs_v := 0.0;
        elsif Msd_v >= 100 then
            -- synthesis translate_off
            assert false
                -- errorMessage() cannot be used to avoid cyclic dependency between olo_base_pkg_math and olo_base_pkg_string
                report "olo_base_pkg_math.fromString() - Value out of supported range (|value| < 1e100): " & input
                severity error;
            -- synthesis translate_on
            Abs_v := real'high;
        elsif Exp10_v >= 0 then
            Abs_v := Mant_v * 10.0**Exp10_v;
        else
            Abs_v := Mant_v / 10.0**(-Exp10_v);
        end if;

        -- Return
        if IsNeg_v then
            return -Abs_v;
        else
            return Abs_v;
        end if;
    end function;

    -- convert string to real array
    function fromString (input : string) return RealArray_t is
        variable Array_v    : RealArray_t(0 to countCommaSepElems(input) - 1) := (others => 0.0);
        variable ArrayIdx_v : natural                                         := 0;
        variable StartIdx_v : natural                                         := 1;
        variable EndIdx_v   : natural                                         := 1;
        variable CharIdx_v  : natural                                         := input'low;
    begin

        -- loop through all characters
        while CharIdx_v <= input'high loop
            if input(CharIdx_v) = ',' then
                EndIdx_v            := CharIdx_v - 1;
                Array_v(ArrayIdx_v) := fromString(input(StartIdx_v to EndIdx_v));
                ArrayIdx_v          := ArrayIdx_v + 1;
                StartIdx_v          := CharIdx_v + 1;
            end if;
            CharIdx_v := CharIdx_v + 1;
        end loop;

        -- handle last element
        if StartIdx_v <= input'high then
            Array_v(ArrayIdx_v) := fromString(input(StartIdx_v to input'high));
        end if;

        return Array_v;
    end function;

    -- *** convert real to string ***
    -- real'image() is not used because its precision is tool dependent (e.g. Questa only prints 7
    -- significant digits). 17 is the minimum number of digits that identifies every double precision
    -- value uniquely: ceil(1 + 53*log10(2)) = 17 for a 53 bit mantissa. With 16 digits, some
    -- neighbouring doubles map to the same string. More digits do not add information.
    function toString (input : real) return string is
        variable Abs_v   : real    := abs(input);
        variable Exp10_v : integer := 0;
        variable Dig_v   : natural;
        variable Str_v   : string(1 to 18);
        variable Last_v  : natural := 3;
    begin
        -- Supported range: 1e-100 <= |value| < 1e100 (smaller values are returned as zero like in fromString)
        if Abs_v < 1.0e-100 then
            return "0.0";
        elsif Abs_v >= 1.0e100 then
            -- synthesis translate_off
            assert false
                -- errorMessage() cannot be used to avoid cyclic dependency between olo_base_pkg_math and olo_base_pkg_string
                report "olo_base_pkg_math.toString() - Value out of supported range (|value| < 1e100): " &
                       real'image(input)
                severity error;
            -- synthesis translate_on
            return real'image(input);
        end if;

        -- Normalize to 1.0 <= Abs_v < 10.0 (rounding can lead to slightly below 1.0 for values just below a power of
        -- ten, slightly above 10.0 is handled by the min() during digit extraction)
        Exp10_v := integer(floor(log10(Abs_v)));
        if Exp10_v >= 0 then
            Abs_v := Abs_v / 10.0**Exp10_v;
        else
            Abs_v := Abs_v * 10.0**(-Exp10_v);
        end if;
        if Abs_v < 1.0 then
            Abs_v   := Abs_v * 10.0;
            Exp10_v := Exp10_v - 1;
        end if;

        -- Extract 17 digits into Str_v(2 to 18), remember the last non-zero digit
        for i in 2 to 18 loop
            Dig_v    := min(integer(floor(Abs_v)), 9); -- min() because rounding may lead to 10.0
            Abs_v    := (Abs_v - real(Dig_v)) * 10.0;
            Str_v(i) := character'val(character'pos('0') + Dig_v);
            if Dig_v /= 0 then
                Last_v := max(Last_v, i);
            end if;
        end loop;

        -- Format as [-]d.ddde[-]x (trailing zeros removed, at least one digit after the decimal point)
        Str_v(1) := Str_v(2);
        Str_v(2) := '.';
        return choose(input < 0.0, "-", "") & Str_v(1 to Last_v) & "e" & integer'image(Exp10_v);
    end function;

    -- *** convert real array to a comma-separated string ***
    function toString (input : RealArray_t) return string is
    begin
        -- Recursively concatenate the elements separated by commas
        if input'length = 0 then
            return "";
        elsif input'length = 1 then
            return toString(input(input'low));
        else
            return toString(input(input'low)) & "," & toString(input(input'low + 1 to input'high));
        end if;
    end function;

    -- *** get the maximum out of an array of integer ***
    function maxArray (a : in IntegerArray_t) return integer is
        variable Max_v : integer := 0;
    begin
        -- Empty array returns zero (unchanged behavior)
        if a'length = 0 then
            return 0;
        end if;

        -- Start from the first element, not from zero (otherwise wrong for same-sign arrays)
        Max_v := a(a'low);

        -- Loop through all elements
        for idx in a'low to a'high loop
            if max(Max_v, a(idx)) > Max_v then
                Max_v := a(idx);
            end if;
        end loop;

        return Max_v;
    end function;

    -- *** get the maximum out of an array of real ***
    function maxArray (a : in RealArray_t) return real is
        variable Max_v : real := 0.0;
    begin
        -- Empty array returns zero (unchanged behavior)
        if a'length = 0 then
            return 0.0;
        end if;

        -- Start from the first element, not from zero (otherwise wrong for same-sign arrays)
        Max_v := a(a'low);

        -- Loop through all elements
        for idx in a'low to a'high loop
            if max(Max_v, a(idx)) > Max_v then
                Max_v := a(idx);
            end if;
        end loop;

        return Max_v;
    end function;

    -- *** get the minimum out of an array of integer ***
    function minArray (a : in IntegerArray_t) return integer is
        variable Min_v : integer := 0;
    begin
        -- Empty array returns zero (unchanged behavior)
        if a'length = 0 then
            return 0;
        end if;

        -- Start from the first element, not from zero (otherwise wrong for same-sign arrays)
        Min_v := a(a'low);

        -- Loop through all elements
        for idx in a'low to a'high loop
            if min(Min_v, a(idx)) < Min_v then
                Min_v := a(idx);
            end if;
        end loop;

        return Min_v;
    end function;

    -- *** get the minimum out of an array of real ***
    function minArray (a : in RealArray_t) return real is
        variable Min_v : real := 0.0;
    begin
        -- Empty array returns zero (unchanged behavior)
        if a'length = 0 then
            return 0.0;
        end if;

        -- Start from the first element, not from zero (otherwise wrong for same-sign arrays)
        Min_v := a(a'low);

        -- Loop through all elements
        for idx in a'low to a'high loop
            if min(Min_v, a(idx)) < Min_v then
                Min_v := a(idx);
            end if;
        end loop;

        return Min_v;
    end function;

end package body;
