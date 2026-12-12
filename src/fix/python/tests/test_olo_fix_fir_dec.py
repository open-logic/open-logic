# ---------------------------------------------------------------------------------------------------
# Copyright (c) 2026 by Oliver Bründler
# Authors: Oliver Bruendler
# ---------------------------------------------------------------------------------------------------

# ---------------------------------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------------------------------
import unittest
import sys
import os
import numpy as np
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from olo_fix import olo_fix_fir_dec
from en_cl_fix_pkg import *

# ---------------------------------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------------------------------
IN_FMT   = FixFormat(1, 0, 15)
OUT_FMT  = FixFormat(1, 0, 15)
COEF_FMT = FixFormat(1, 0, 17)

# All numerical comparisons allow 1% deviation
RTOL = 0.01


def exact_fir_dec(inp, coefs, in_fmt, coef_fmt, out_fmt, ratio, guard_bits, rnd, sat):
    # Independent exact reference: integer convolution, wrap to the accumulator, output resize
    xq = cl_fix_from_real(np.array(inp, dtype=float), in_fmt)
    if cl_fix_is_wide(in_fmt):
        x = [int(v) for v in xq]  # wide formats are represented as integers already
    else:
        x = [int(round(v * 2**in_fmt.F)) for v in xq]
    c = [int(round(v * 2**coef_fmt.F)) for v in cl_fix_from_real(np.array(coefs, dtype=float), coef_fmt)]
    accu_fmt = FixFormat(1, out_fmt.I + guard_bits, in_fmt.F + coef_fmt.F)
    width = cl_fix_width(accu_fmt)
    out = []
    for n in range(0, len(x), ratio):
        acc = sum(c[k] * x[n-k] for k in range(len(c)) if n-k >= 0)
        out.append(((acc + 2**(width-1)) % 2**width) - 2**(width-1))
    out = np.array(out, dtype=object)
    if not cl_fix_is_wide(accu_fmt):
        out = out.astype(float) * 2.0**-accu_fmt.F
    return cl_fix_resize(out, accu_fmt, out_fmt, rnd, sat)


# ---------------------------------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------------------------------
class TestOloFixFirDec(unittest.TestCase):

    def setUp(self):
        # Default filter: 15 taps, coefficients linspace from 0 to (taps-1)/taps
        self.n_taps = 15
        self.ratio  = 3
        self.coefs  = np.linspace(0, (self.n_taps - 1) / self.n_taps, self.n_taps)
        self.dut    = olo_fix_fir_dec(IN_FMT, OUT_FMT, COEF_FMT, self.ratio, self.coefs)

        # Full-scale dirac pulse (length = number of taps)
        dirac    = np.zeros(self.n_taps*2)
        dirac[0] = cl_fix_max_value(IN_FMT)
        self.dirac = cl_fix_from_real(dirac, IN_FMT)

        # For a dirac at full scale the (decimated) impulse response equals the decimated
        # coefficients scaled by the input amplitude.
        self.expected = np.zeros(self.n_taps*2//self.ratio)
        response = self.coefs[0::self.ratio] * cl_fix_max_value(IN_FMT)
        self.expected[0:len(response)] = response

        # Test Ratio 1
        self.expected_r1 = np.zeros(self.n_taps*2)
        response = self.coefs * cl_fix_max_value(IN_FMT)
        self.expected_r1[0:len(response)] = response      

    # -----------------------------------------------------------------------------------------------
    # Basic functionality
    # -----------------------------------------------------------------------------------------------
    def test_dirac_basic(self):
        out = self.dut.process(self.dirac)
        np.testing.assert_allclose(out, self.expected, atol=2 ** -OUT_FMT.F)

    def test_ratio1(self):
        dut = olo_fix_fir_dec(IN_FMT, OUT_FMT, COEF_FMT, ratio=1, coefs=self.coefs)
        out = dut.process(self.dirac)
        np.testing.assert_allclose(out, self.expected_r1, atol=2 ** -OUT_FMT.F)

    def test_reset_state(self):
        out = self.dut.process([0.5, 0.5, 0.5])  # Fill delay line with non-zero values
        self.dut.reset() #reset
        out = self.dut.process(self.dirac)
        np.testing.assert_allclose(out, self.expected, atol=2 ** -OUT_FMT.F)

    def test_dirac_sample_wise(self):
        out = np.concatenate([self.dut.next(np.array([x])) for x in self.dirac])
        np.testing.assert_allclose(out, self.expected, atol=2 ** -OUT_FMT.F)

    def test_dirac_two_calls(self):
        split = 7
        out = np.concatenate([self.dut.next(self.dirac[:split]),
                              self.dut.next(self.dirac[split:])])
        np.testing.assert_allclose(out, self.expected, atol=2 ** -OUT_FMT.F)

    # -----------------------------------------------------------------------------------------------
    # Guard bits / accumulator overflow
    # -----------------------------------------------------------------------------------------------
    def test_accu_overflow(self):        
        self.n_taps = 15
        self.ratio  = 1
        self.coefs  = np.full(self.n_taps, 0.5) 
        self.dut    = olo_fix_fir_dec(IN_FMT, OUT_FMT, COEF_FMT, self.ratio, self.coefs, saturate=FixSaturate.Sat_s)

        inp = cl_fix_from_real(np.full(14, 0.5), IN_FMT)
        out = self.dut.process(inp)
        maxv = cl_fix_max_value(IN_FMT)
        minv = cl_fix_min_value(IN_FMT)
        # Up to 2.0 it is limited, at 2.0 it wraps around but is limited negatively
        #Unwrapped value 0.25, 0.5, 0.75, 1.0,  1.25, 1.5,  1.75, 2.0,  2.25, 2.5,  2.75, 3.0, 3.25, 3.5
        out_exp =       [0.25, 0.5, 0.75, maxv, maxv, maxv, maxv, minv, minv, minv, minv, minv, -0.75, -0.5]
        np.testing.assert_allclose(out, out_exp, atol=2 ** -OUT_FMT.F)


    def test_guard_bits_prevent_overflow(self):
        self.n_taps = 15
        self.ratio  = 1
        self.coefs  = np.full(self.n_taps, 0.5) 
        self.dut    = olo_fix_fir_dec(IN_FMT, OUT_FMT, COEF_FMT, self.ratio, self.coefs, guard_bits=5, saturate=FixSaturate.Sat_s)

        inp = cl_fix_from_real(np.full(14, 0.5), IN_FMT)
        out = self.dut.process(inp)
        maxv = cl_fix_max_value(IN_FMT)
        minv = cl_fix_min_value(IN_FMT)
        # Up to 2.0 it is limited, at 2.0 it wraps around but is limited negatively
        #Unwrapped value 0.25, 0.5, 0.75, 1.0,  1.25, 1.5,  1.75, 2.0,  2.25, 2.5,  2.75, 3.0, 3.25, 3.5
        out_exp =       [0.25, 0.5, 0.75, maxv, maxv, maxv, maxv, maxv, maxv, maxv, maxv, maxv, maxv, maxv]
        np.testing.assert_allclose(out, out_exp, atol=2 ** -OUT_FMT.F)

    # -----------------------------------------------------------------------------------------------
    # Exactness (floating point is not sufficient for wide formats or large intermediate sums)
    # -----------------------------------------------------------------------------------------------
    def check_exact(self, in_fmt, coef_fmt, out_fmt, ratio, coefs, inp, blocks=1):
        rnd, sat = FixRound.NonSymPos_s, FixSaturate.Sat_s
        dut = olo_fix_fir_dec(in_fmt, out_fmt, coef_fmt, ratio, coefs, guard_bits=1, round=rnd, saturate=sat)
        dut.reset()
        out = np.concatenate([np.array(dut.next(b), dtype=float) for b in np.array_split(inp, blocks)])
        exp = np.array(exact_fir_dec(inp, coefs, in_fmt, coef_fmt, out_fmt, ratio, 1, rnd, sat), dtype=float)
        np.testing.assert_array_equal(out, exp)

    def test_exact_wide_accu(self):
        # Accumulator (1,1,52) is 54 bits wide
        rng = np.random.default_rng(1)
        self.check_exact(FixFormat(1, 0, 26), FixFormat(1, 0, 26), FixFormat(1, 0, 40), 2,
                         rng.uniform(-0.25, 0.25, 20), rng.uniform(-1, 1, 300), blocks=3)

    def test_exact_very_wide(self):
        # Input wider than 53 bits, sum of all products does not fit into int64
        rng = np.random.default_rng(2)
        self.check_exact(FixFormat(1, 0, 56), FixFormat(1, 0, 32), FixFormat(1, 0, 60), 3,
                         rng.uniform(-0.25, 0.25, 9), rng.uniform(-1, 1, 100))

    def test_exact_large_intermediate_sums(self):
        # Accumulator is 51 bits wide but the intermediate sums (before wrapping) need more than 53 bits
        rng = np.random.default_rng(3)
        taps = 200
        coefs = 0.9*np.sign(rng.uniform(-1, 1, taps)) + rng.uniform(-2**-20, 2**-20, taps)
        inp = np.concatenate([np.sign(coefs[::-1])*0.99 + rng.uniform(-2**-20, 2**-20, taps)]*3)
        self.check_exact(FixFormat(1, 0, 24), FixFormat(1, 0, 25), FixFormat(1, 0, 49), 1, coefs, inp, blocks=4)

    # -----------------------------------------------------------------------------------------------
    # Parameter assertions
    # -----------------------------------------------------------------------------------------------
    def test_assert_ratio_positive(self):
        with self.assertRaises(AssertionError):
            olo_fix_fir_dec(IN_FMT, OUT_FMT, COEF_FMT, 0, self.coefs)

    def test_assert_guard_bits_nonnegative(self):
        with self.assertRaises(AssertionError):
            olo_fix_fir_dec(IN_FMT, OUT_FMT, COEF_FMT, self.ratio, self.coefs, guard_bits=-1)


if __name__ == "__main__":
    unittest.main()
