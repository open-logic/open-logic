# ---------------------------------------------------------------------------------------------------
# Copyright (c) 2026 by Oliver Bründler
# Authors: Oliver Bruendler
# ---------------------------------------------------------------------------------------------------

# ---------------------------------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------------------------------
from en_cl_fix_pkg import *
import numpy as np
import math

from .olo_fix_sin import olo_fix_sin

# ---------------------------------------------------------------------------------------------------
# Class
# ---------------------------------------------------------------------------------------------------
class olo_fix_dds:

    """
    Model of olo_fix_dds entity.

    Direct digital synthesizer (DDS) with complex output (sine and cosine). Phase step and phase
    offset are given in rotations (0.0 = 0 degrees, 1.0 = 360 degrees).

    The model only implements one channel. For multi-channel (TDM) operation, multiple instances of
    the model must be created (one per channel).

    The In_Restart input of the entity is modeled by reset(): calling reset() before a sample sets
    the accumulator to zero, hence the output phase of that sample is the phase offset.
    """

    # ---------------------------------------------------------------------------------------------------
    # Constructor
    # ---------------------------------------------------------------------------------------------------
    def __init__(self,
                 phase_fmt : FixFormat,
                 out_fmt : FixFormat,
                 round : FixRound = FixRound.NonSymPos_s):
        """
        Constructor of the olo_fix_dds class

        :param phase_fmt: Format of phase step, phase offset and accumulator. Must be (0, 0, N).
        :param out_fmt: Format of the sine/cosine output. Must be (1, 0, 10..20) or (1, 1, 10..20).
        :param round: Rounding mode of the output stage
        """
        if phase_fmt.S != 0 or phase_fmt.I != 0:
            raise ValueError(f"olo_fix_dds: phase_fmt {phase_fmt} must be of the form (0, 0, N)")

        self.phase_fmt = phase_fmt
        self.out_fmt = out_fmt

        # The phase is rounded to three fractional bits more than the output before the sine
        # calculation. Same rule as in the VHDL entity.
        # olo_fix_sin requires at least three fractional bits, narrower phases are zero padded
        self.sin_phase_fmt = FixFormat(0, 0, max(min(phase_fmt.F, out_fmt.F + 3), 3))
        self._sin = olo_fix_sin(self.sin_phase_fmt, out_fmt, round, FixSaturate.None_s)
        self.peak = self._sin.peak
        self._int_type = np.uint64 if phase_fmt.F <= 64 else object

        self.reset()

    # ---------------------------------------------------------------------------------------------------
    # Public Methods
    # ---------------------------------------------------------------------------------------------------
    def reset(self):
        """
        Reset state of the component (accumulator zero)
        """
        self._accu = np.uint64(0) if self._int_type is np.uint64 else 0

    def next(self, phase_step, phase_offset):
        """
        Process next N samples (continuing from the current accumulator state)

        :param phase_step: Phase step per sample in rotations
        :param phase_offset: Phase offset in rotations
        :return: Tuple (sine, cosine)
        """
        # Convert to integers with the LSB of the phase format (wrapping, like the hardware does for any bit pattern)
        step_int = self._to_int(phase_step)
        offset_int = self._to_int(phase_offset)
        if not len(step_int) == len(offset_int):
            raise ValueError("olo_fix_dds: phase_step and phase_offset must have the same length")

        # Phase accumulation (vectorized). The accumulator before sample i is the stored accumulator plus all
        # steps before sample i. For F <= 64, unsigned 64 bit arithmetic is used: it wraps modulo 2^64, which is a
        # multiple of 2^F, so masking the result is exact for any number of samples. Wider formats use
        # arbitrary-precision integers.
        if self._int_type is np.uint64:
            mask = np.uint64(2**self.phase_fmt.F - 1)
            with np.errstate(over='ignore'):
                accu_before = (self._accu + np.cumsum(step_int, dtype=np.uint64) - step_int) & mask
                phase_int = (accu_before + offset_int) & mask
                if len(step_int) > 0:
                    self._accu = (accu_before[-1] + step_int[-1]) & mask
        else:
            modulo = 2**self.phase_fmt.F
            accu_before = (self._accu + np.cumsum(step_int, dtype=object) - step_int) % modulo
            phase_int = (accu_before + offset_int) % modulo
            if len(step_int) > 0:
                self._accu = (accu_before[-1] + step_int[-1]) % modulo

        # Phase rounding (wrapping from 1.0 to 0.0). Phases wider than 53 bits are first truncated to 53 bits: the
        # rounding to sin_phase_fmt (at most 23 fractional bits, round half up) only depends on the bits down to
        # one bit below the result LSB, so dropping lower bits does not change the result.
        trunc_fmt = FixFormat(0, 0, min(self.phase_fmt.F, 53))
        if self.phase_fmt.F > 53:
            phase_int = phase_int >> (self.phase_fmt.F - 53)
        phase = cl_fix_from_integer(np.asarray(phase_int).astype(np.int64), trunc_fmt)
        sin_phase = cl_fix_resize(phase, trunc_fmt, self.sin_phase_fmt, FixRound.NonSymPos_s, FixSaturate.None_s)

        # Sine / Cosine
        return self._sin.next(sin_phase)

    def _to_int(self, data):
        """
        Convert real values (rotations) or the arbitrary-precision integer representation of wide formats to
        integers with the LSB of phase_fmt, wrapped to one rotation.
        """
        data = np.atleast_1d(np.asarray(data))
        if data.dtype == object:
            ints = data % 2**self.phase_fmt.F
        else:
            # Truncation like cl_fix_resize(), wrapping to one rotation
            data = data.astype(float)
            if self._int_type is np.uint64:
                # All steps are exact: scaling by a power of two, floor and fmod (|rem| < 2^F <= 2^64). Negative
                # remainders are wrapped in uint64 arithmetic (modulo 2^64, a multiple of 2^F).
                rem = np.fmod(np.floor(data * 2.0**self.phase_fmt.F), 2.0**self.phase_fmt.F)
                mag = np.abs(rem).astype(np.uint64)
                with np.errstate(over='ignore'):
                    return np.where(rem < 0, np.uint64(0) - mag, mag) & np.uint64(2**self.phase_fmt.F - 1)
            ints = np.array([math.floor(v * 2.0**self.phase_fmt.F) % 2**self.phase_fmt.F for v in data], dtype=object)
        return ints.astype(self._int_type)

    def process(self, phase_step, phase_offset):
        """
        Process samples (starting from reset state)

        :param phase_step: Phase step per sample in rotations
        :param phase_offset: Phase offset in rotations
        :return: Tuple (sine, cosine)
        """
        self.reset()
        return self.next(phase_step, phase_offset)
