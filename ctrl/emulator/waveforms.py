"""Charge-balanced pulse shapes and their rendering into AWG sample buffers.

An *event* is one pulse group (biphasic, triphasic, asymmetric recovery or a
biphasic pair).  Shapes are lists of :class:`Segment`; every shape has a zero
signed integral, both in continuous time and after quantisation to samples.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum

from . import config
from .faults import EnvelopeError

_EPSILON = 1e-9


class Shape(Enum):
    """Pulse shapes used by the section 8 program library."""

    BIPHASIC = "biphasic"
    TRIPHASIC = "triphasic"
    RECOVERY = "recovery"  # program 5: lead, main, 30 %-width recovery
    BIPHASIC_PAIR = "biphasic_pair"  # program 10


@dataclass(frozen=True)
class Segment:
    """A constant-level stretch of an event; ``amplitude`` is in [-1, 1]."""

    duration_s: float
    amplitude: float


@dataclass(frozen=True)
class Phase:
    """A non-zero segment placed on a time axis."""

    start_s: float
    duration_s: float
    amplitude: float


def _assemble(
    shape: Shape,
    main: float,
    recovery: float,
    gap: float,
    pair_gap: float,
) -> list[tuple[float, float]]:
    """Lay out ``(length, amplitude)`` pairs in whatever length unit is given."""
    if shape is Shape.BIPHASIC:
        parts = [(main, 1.0), (gap, 0.0), (main, -1.0)]
    elif shape is Shape.TRIPHASIC:
        outer = config.TRIPHASIC_OUTER_AMPLITUDE
        parts = [(main, outer), (gap, 0.0), (main, -1.0), (gap, 0.0), (main, outer)]
    elif shape is Shape.RECOVERY:
        parts = [(main - recovery, 1.0), (gap, 0.0), (main, -1.0), (gap, 0.0), (recovery, 1.0)]
    elif shape is Shape.BIPHASIC_PAIR:
        one = [(main, 1.0), (gap, 0.0), (main, -1.0)]
        parts = [*one, (pair_gap, 0.0), *one]
    else:  # pragma: no cover - exhaustive over Shape
        raise EnvelopeError(f"unknown shape {shape}")
    return [(length, amplitude) for length, amplitude in parts if length > 0]


def segments(
    shape: Shape,
    width_s: float,
    gap_s: float = config.INTERPHASE_GAP_S,
    pair_gap_s: float = config.PAIR_GAP_S,
) -> tuple[Segment, ...]:
    """Ideal segments of one event whose main phase lasts ``width_s``."""
    if width_s <= 0 or gap_s < 0 or pair_gap_s < 0:
        raise EnvelopeError("widths must be positive and gaps non-negative")
    recovery = config.RECOVERY_WIDTH_FRACTION * width_s
    parts = _assemble(shape, width_s, recovery, gap_s, pair_gap_s)
    return tuple(Segment(length, amplitude) for length, amplitude in parts)


def duration(parts: Sequence[Segment]) -> float:
    """Sum of all phases and gaps."""
    return sum(part.duration_s for part in parts)


def net_integral(parts: Sequence[Segment]) -> float:
    """Signed integral per amp of peak current (zero when charge balanced)."""
    return sum(part.duration_s * part.amplitude for part in parts)


def absolute_integral(parts: Sequence[Segment]) -> float:
    """Unsigned integral per amp of peak current."""
    return sum(part.duration_s * abs(part.amplitude) for part in parts)


def square_integral(parts: Sequence[Segment]) -> float:
    """Integral of amplitude squared; feeds RMS and energy."""
    return sum(part.duration_s * part.amplitude**2 for part in parts)


def flux_width(parts: Sequence[Segment]) -> float:
    """Longest equivalent full-voltage excursion of the transformer core.

    Conservative: every driven segment is charged the full compliance voltage
    in the direction of its polarity, and the peak of the running sum counts.
    A single longest phase is also a lower bound for the result.
    """
    running = 0.0
    peak = 0.0
    longest = 0.0
    for part in parts:
        if part.amplitude:
            running += math.copysign(part.duration_s, part.amplitude)
            peak = max(peak, abs(running))
            longest = max(longest, part.duration_s)
    return max(peak, longest)


@dataclass(frozen=True)
class ChannelPlan:
    """One generator channel's burst: ``repeat`` x (``wait`` then ``run``).

    ``samples`` are normalised to [-1, 1] and span exactly ``run_s``.
    ``amplitude_a`` is the equivalent output current at sample value 1.
    """

    channel: int
    samples: tuple[float, ...]
    run_s: float
    wait_s: float
    repeat: int
    amplitude_a: float
    phases: tuple[Phase, ...]  # within one frame, as quantised

    @property
    def amplitude_v(self) -> float:
        """AWG peak voltage for the LV emulator scaling."""
        return self.amplitude_a * config.AWG_VOLTS_PER_AMP

    @property
    def frequency_hz(self) -> float:
        """Playback frequency that makes the buffer last ``run_s``."""
        return 1.0 / self.run_s

    def expected_phases(self) -> tuple[Phase, ...]:
        """Every phase of the burst, timed from the generator start."""
        period = self.wait_s + self.run_s
        return tuple(
            Phase(repeat * period + self.wait_s + phase.start_s, phase.duration_s, phase.amplitude)
            for repeat in range(self.repeat)
            for phase in self.phases
        )


def render_frame(
    shape: Shape,
    width_s: float,
    delay_s: float,
    frame_s: float,
    sample_count: int = config.AWG_BUFFER_SAMPLES,
    gap_s: float = config.INTERPHASE_GAP_S,
    pair_gap_s: float = config.PAIR_GAP_S,
) -> tuple[tuple[float, ...], tuple[Phase, ...]]:
    """Render one event, delayed by ``delay_s``, into a ``frame_s`` buffer.

    Phase lengths are rounded down to whole samples, so a rendered width never
    exceeds the requested one, and the sample counts are chosen so that the
    signed sum is exactly zero.  The last sample is always zero.
    """
    if frame_s <= 0 or sample_count < 2:
        raise EnvelopeError("empty frame")
    step = frame_s / sample_count  # playback time of one sample

    def count(length_s: float) -> int:
        return int(length_s / step + _EPSILON)

    main = count(width_s)
    recovery = int(round(config.RECOVERY_WIDTH_FRACTION * main))
    smallest = min(main - recovery, recovery) if shape is Shape.RECOVERY else main
    if smallest < config.AWG_MIN_SAMPLES_PER_PHASE:
        raise EnvelopeError(
            f"{width_s * 1e6:.0f} us phase cannot be rendered in a {frame_s * 1e3:.2f} ms frame"
        )
    parts = _assemble(shape, main, recovery, count(gap_s), count(pair_gap_s))
    samples = [0.0] * sample_count
    phases: list[Phase] = []
    index = count(delay_s)
    for length, amplitude in parts:
        end = index + int(length)
        if end > sample_count - 1:
            raise EnvelopeError("event does not fit its frame")
        if amplitude:
            samples[index:end] = [amplitude] * (end - index)
            phases.append(Phase(index * step, (end - index) * step, amplitude))
        index = end
    if abs(sum(samples)) > _EPSILON:
        raise EnvelopeError("rendered event is not charge balanced")
    return tuple(samples), tuple(phases)


def am_sine(time_s: float, rate_hz: float, depth: float) -> float:
    """Sine amplitude modulation: swings between ``1 - depth`` and 1."""
    return 1.0 - depth * 0.5 * (1.0 + math.cos(2.0 * math.pi * rate_hz * time_s))


def square_gate(time_s: float, rate_hz: float, duty: float) -> bool:
    """Square gate that is open for the first ``duty`` fraction of each period."""
    return (time_s * rate_hz) % 1.0 < duty


def linear_ramp(time_s: float, ramp_s: float, start: float, end: float) -> float:
    """Ramp from ``start`` to ``end`` over ``ramp_s``, then hold."""
    if ramp_s <= 0:
        return end
    fraction = min(max(time_s / ramp_s, 0.0), 1.0)
    return start + (end - start) * fraction
