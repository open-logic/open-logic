# ---------------------------------------------------------------------------------------------------
# Copyright (c) 2026 by Oliver Bründler
# Authors: Oliver Bruendler
# ---------------------------------------------------------------------------------------------------

# ---------------------------------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------------------------------

# Import en_cl_fix
import unittest
import sys
import os
import numpy as np
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from olo_fix import olo_fix_dds, olo_fix_sin
from en_cl_fix_pkg import *

# Note: Test coverage is OK for the Open Logic code, it does not cover all numerics because
#       this is covered by en_cl_fix_pkg tests already.
class TestOloFixDds(unittest.TestCase):

    PHASE_FMT = FixFormat(0, 0, 24)
    OUT_FMT = FixFormat(1, 0, 16)

    # -----------------------------------------------------------------------------------------------
    # Parameter Checks
    # -----------------------------------------------------------------------------------------------
    def test_illegal_phase_fmt(self):
        for fmt in [FixFormat(1, 0, 24), FixFormat(0, 1, 24)]:
            with self.assertRaises(ValueError):
                olo_fix_dds(fmt, self.OUT_FMT)

    def test_length_mismatch(self):
        dut = olo_fix_dds(self.PHASE_FMT, self.OUT_FMT)
        with self.assertRaises(ValueError):
            dut.process([0.1, 0.1], [0.0])

    def test_sin_phase_fmt(self):
        # Phase is rounded to out_fmt.F + 3 fractional bits, but never widened
        self.assertEqual(olo_fix_dds(FixFormat(0, 0, 32), self.OUT_FMT).sin_phase_fmt, FixFormat(0, 0, 19))
        self.assertEqual(olo_fix_dds(FixFormat(0, 0, 18), self.OUT_FMT).sin_phase_fmt, FixFormat(0, 0, 18))
        # olo_fix_sin requires at least three fractional bits, narrower phases are zero padded
        self.assertEqual(olo_fix_dds(FixFormat(0, 0, 1), self.OUT_FMT).sin_phase_fmt, FixFormat(0, 0, 3))
        self.assertEqual(olo_fix_dds(FixFormat(0, 0, 3), self.OUT_FMT).sin_phase_fmt, FixFormat(0, 0, 3))

    def test_narrow_phase_fmt(self):
        # Phases with less than three fractional bits are exact multiples of 1/4 or 1/2 rotations
        for m in [1, 2]:
            dut = olo_fix_dds(FixFormat(0, 0, m), self.OUT_FMT)
            n = 8
            step = 2**-m
            sin_val, cos_val = dut.process(np.full(n, step), np.zeros(n))
            phase = np.arange(n) * step
            np.testing.assert_allclose(sin_val, np.round(np.sin(2*np.pi*phase), 12)*dut.peak, atol=2**-self.OUT_FMT.F)
            np.testing.assert_allclose(cos_val, np.round(np.cos(2*np.pi*phase), 12)*dut.peak, atol=2**-self.OUT_FMT.F)

    # -----------------------------------------------------------------------------------------------
    # Functionality
    # -----------------------------------------------------------------------------------------------
    def test_first_sample_is_offset(self):
        dut = olo_fix_dds(self.PHASE_FMT, self.OUT_FMT)
        sin_val, cos_val = dut.process([0.1], [0.25])
        self.assertEqual(sin_val[0], dut.peak)
        self.assertEqual(cos_val[0], 0.0)

    def test_frequency(self):
        # Step of 1/16 rotation produces a wave with period 16, compare against olo_fix_sin
        dut = olo_fix_dds(self.PHASE_FMT, self.OUT_FMT)
        n = 40
        sin_val, cos_val = dut.process(np.full(n, 1/16), np.full(n, 0.125))
        phase = (np.arange(n)/16 + 0.125) % 1.0
        ref_sin, ref_cos = olo_fix_sin(dut.sin_phase_fmt, self.OUT_FMT).process(phase)
        np.testing.assert_array_equal(sin_val, ref_sin)
        np.testing.assert_array_equal(cos_val, ref_cos)

    def test_accuracy(self):
        # Odd phase step with full resolution, error must stay below 1.5 LSB (including phase rounding)
        dut = olo_fix_dds(FixFormat(0, 0, 32), self.OUT_FMT)
        n = 300
        step = cl_fix_from_real(0.0123456789, FixFormat(0, 0, 32))
        sin_val, cos_val = dut.process(np.full(n, step), np.zeros(n))
        phase = np.arange(n) * step
        sin_err = np.max(np.abs(sin_val - np.sin(2*np.pi*phase)*dut.peak))*2**self.OUT_FMT.F
        cos_err = np.max(np.abs(cos_val - np.cos(2*np.pi*phase)*dut.peak))*2**self.OUT_FMT.F
        self.assertLess(sin_err, 1.5)
        self.assertLess(cos_err, 1.5)

    def test_wrapping(self):
        # Negative inputs and inputs above one rotation wrap
        dut_wrap = olo_fix_dds(self.PHASE_FMT, self.OUT_FMT)
        dut_ref = olo_fix_dds(self.PHASE_FMT, self.OUT_FMT)
        n = 20
        sin_wrap, cos_wrap = dut_wrap.process(np.full(n, -0.1), np.full(n, 1.3))
        sin_ref, cos_ref = dut_ref.process(np.full(n, 0.9), np.full(n, 0.3))
        np.testing.assert_array_equal(sin_wrap, sin_ref)
        np.testing.assert_array_equal(cos_wrap, cos_ref)

    def test_phase_rounding_wraps(self):
        # A phase that rounds up to 1.0 must wrap to 0.0 (sine 0, cosine peak)
        dut = olo_fix_dds(self.PHASE_FMT, self.OUT_FMT)
        sin_val, cos_val = dut.process([0.0], [1.0 - 2**-24])
        self.assertEqual(sin_val[0], 0.0)
        self.assertEqual(cos_val[0], dut.peak)

    def test_restart(self):
        # reset() in the middle of a stream models a restart: the sequence starts over
        n = 10
        dut = olo_fix_dds(self.PHASE_FMT, self.OUT_FMT)
        sin_a, _ = dut.process(np.full(5, 0.05), np.zeros(5))
        dut.reset()
        sin_b, _ = dut.next(np.full(5, 0.05), np.zeros(5))
        sin_ref, _ = olo_fix_dds(self.PHASE_FMT, self.OUT_FMT).process(np.full(n, 0.05), np.zeros(n))
        np.testing.assert_array_equal(sin_a, sin_ref[:5])
        np.testing.assert_array_equal(sin_b, sin_ref[:5])

    def test_long_input(self):
        # Any number of samples per call (the accumulation is exact modulo 2^F, also when the sum of all steps
        # exceeds 64 bits). Compare against chunked processing and the exact accumulator state.
        n = 2**16
        for m in [48, 53, 64, 80]:
            fmt = FixFormat(0, 0, m)
            step = 1.0 - 2.0**-48
            dut = olo_fix_dds(fmt, self.OUT_FMT)
            sin_all, cos_all = dut.process(np.full(n, step), np.zeros(n))
            self.assertEqual(int(dut._accu), (n * int(step * 2**m)) % 2**m)
            dut.reset()
            chunks = [dut.next(np.full(n // 4, step), np.zeros(n // 4)) for _ in range(4)]
            np.testing.assert_array_equal(np.concatenate([c[0] for c in chunks]), sin_all)
            np.testing.assert_array_equal(np.concatenate([c[1] for c in chunks]), cos_all)

    def test_input_wrapping(self):
        # Inputs are truncated to the phase format and wrapped to one rotation (exact also for tiny negative values)
        for m in [32, 64, 80]:
            dut = olo_fix_dds(FixFormat(0, 0, m), self.OUT_FMT)
            dut.process([-2.0**-80, 1.25, -0.75], [0.0, 0.0, 0.0])
            self.assertEqual(int(dut._accu), (2**m - 1 + 2**(m - 2) + 2**(m - 2)) % 2**m)

    def test_next_vs_process(self):
        # next() continues with the accumulator state, process() restarts
        steps = np.linspace(0.01, 0.2, 21)
        offsets = np.linspace(0.0, 0.5, 21)
        dut = olo_fix_dds(self.PHASE_FMT, self.OUT_FMT)
        sin_all, _ = dut.process(steps, offsets)
        sin_a, _ = dut.process(steps[:8], offsets[:8])
        sin_b, _ = dut.next(steps[8:], offsets[8:])
        np.testing.assert_array_equal(np.concatenate((sin_a, sin_b)), sin_all)
        sin_again, _ = dut.process(steps, offsets)
        np.testing.assert_array_equal(sin_again, sin_all)

    def test_wide_phase_fmt(self):
        # Phase formats wider than 53 bits: steps/offsets with only 32 fractional bits must give the same
        # results as a 32 bit accumulator (also for chunked processing and wrapping)
        rng = np.random.default_rng(0)
        steps = np.floor(rng.uniform(0.0, 1.0, 300) * 2**32) / 2**32
        offsets = np.floor(rng.uniform(0.0, 1.0, 300) * 2**32) / 2**32
        sin_exp, cos_exp = olo_fix_dds(FixFormat(0, 0, 32), self.OUT_FMT).process(steps, offsets)
        for m in [54, 64, 80]:
            dut = olo_fix_dds(FixFormat(0, 0, m), self.OUT_FMT)
            dut.reset()
            sin_a, cos_a = dut.next(steps[:100], offsets[:100])
            sin_b, cos_b = dut.next(steps[100:], offsets[100:])
            np.testing.assert_array_equal(np.concatenate((sin_a, sin_b)), sin_exp)
            np.testing.assert_array_equal(np.concatenate((cos_a, cos_b)), cos_exp)

    def test_wide_phase_fmt_integer_input(self):
        # Wide formats also accept the arbitrary-precision integer representation of en_cl_fix
        fmt = FixFormat(0, 0, 64)
        steps = cl_fix_from_real(np.array([0.25, 0.25, 0.25]), fmt)
        offsets = cl_fix_from_real(np.array([0.0, 0.0, 0.0]), fmt)
        dut = olo_fix_dds(fmt, self.OUT_FMT)
        sin_val, cos_val = dut.process(steps, offsets)
        np.testing.assert_array_equal(sin_val, [0.0, dut.peak, 0.0])
        np.testing.assert_array_equal(cos_val, [dut.peak, 0.0, -dut.peak])
        with self.assertRaises(ValueError):
            dut.process(steps, offsets[:2])

    def test_scalar_input(self):
        dut = olo_fix_dds(self.PHASE_FMT, self.OUT_FMT)
        sin_val, cos_val = dut.next(0.25, 0.0)
        self.assertEqual(sin_val[0], 0.0)
        self.assertEqual(cos_val[0], dut.peak)
        sin_val, cos_val = dut.next(0.25, 0.0)
        self.assertEqual(sin_val[0], dut.peak)
        self.assertEqual(cos_val[0], 0.0)

if __name__ == "__main__":
    unittest.main()
