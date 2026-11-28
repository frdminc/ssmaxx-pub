"""Turn program settings into one burst per control cycle.

Output is delivered as gated bursts: each cycle plays a finite burst inside
``BURST_WINDOW_S`` and observes it.  Time between windows is silent, so the
delivered rate is below the nominal rate when the period is near or under the
cycle length; :attr:`AScheduler.events` reports what was really played.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from . import config
from .envelope import validate_a_settings
from .faults import EnvelopeError
from .programs import ASpec, BSpec
from .waveforms import (
    ChannelPlan,
    Shape,
    am_sine,
    duration,
    linear_ramp,
    render_frame,
    segments,
    square_gate,
)


@dataclass(frozen=True)
class ASettings:
    """Operator-chosen Channel A values (peak current, final rate)."""

    rate_hz: float
    width_s: float
    current_a: float
    am_rate_hz: float | None = None
    am_depth: float | None = None
    gate_rate_hz: float | None = None
    gate_duty: float | None = None
    rate_sweep_s: float | None = None
    offset_sweep_s: float | None = None
    a2_ratio: bool = False
    auto_off_s: float | None = None


def default_a_settings(spec: ASpec) -> ASettings:
    """Gentlest observable settings of a program."""
    current = min(max(spec.current_a.low, config.DEFAULT_CURRENT_A), spec.current_a.high)
    return ASettings(
        rate_hz=spec.rate_hz.low,
        width_s=spec.width_s.low,
        current_a=current,
        am_rate_hz=spec.am_rate_hz.low if spec.am_rate_hz else None,
        am_depth=spec.am_depth.low if spec.am_depth else None,
        gate_rate_hz=spec.gate_rate_hz.low if spec.gate_rate_hz else None,
        gate_duty=spec.gate_duty.high if spec.gate_duty else None,
        rate_sweep_s=spec.rate_sweep_s.low if spec.rate_sweep_s else None,
        offset_sweep_s=spec.offset_sweep_s.low if spec.offset_sweep_s else None,
        auto_off_s=spec.auto_off_s.low if spec.auto_off_s else None,
    )


def check_a_settings(spec: ASpec, settings: ASettings, max_load_ohm: float) -> None:
    """Validate the peak settings, every modulation value and the sweep start."""
    rates = {settings.rate_hz}
    if spec.rate_sweep_s:
        rates.add(spec.rate_hz.low)
    for rate in rates:
        validate_a_settings(spec, rate, settings.width_s, settings.current_a, max_load_ohm)
    for label, value, allowed in (
        ("AM rate", settings.am_rate_hz, spec.am_rate_hz),
        ("AM depth", settings.am_depth, spec.am_depth),
        ("gate rate", settings.gate_rate_hz, spec.gate_rate_hz),
        ("gate duty", settings.gate_duty, spec.gate_duty),
        ("rate sweep", settings.rate_sweep_s, spec.rate_sweep_s),
        ("offset sweep", settings.offset_sweep_s, spec.offset_sweep_s),
        ("auto-off", settings.auto_off_s, spec.auto_off_s),
    ):
        if allowed is None:
            if value is not None:
                raise EnvelopeError(f"{label} is not part of this program")
        elif value is None or value not in allowed:
            raise EnvelopeError(f"{label} {value} outside program range {allowed}")
    if settings.a2_ratio and not (
        spec.a2_ratio_rate_hz and settings.rate_hz in spec.a2_ratio_rate_hz
    ):
        raise EnvelopeError("rate-ratio variant not available at this rate")


class AScheduler:
    """Produces the two generator plans for each cycle."""

    def __init__(self, spec: ASpec, settings: ASettings) -> None:
        self.spec = spec
        self.settings = settings
        self.events = [0, 0]
        self._due = [0.0, 0.0]

    def _rate(self, channel: int, elapsed_s: float) -> float:
        rate = self.settings.rate_hz
        if self.settings.rate_sweep_s:
            rate = linear_ramp(elapsed_s, self.settings.rate_sweep_s, self.spec.rate_hz.low, rate)
        if channel == 1 and self.settings.a2_ratio and self.spec.a2_rate_ratio:
            rate *= self.spec.a2_rate_ratio
        return rate

    def current(self, elapsed_s: float) -> float:
        """Peak current for this cycle after ramps, modulation and gating."""
        s = self.settings
        value = s.current_a
        if s.rate_sweep_s:
            value = linear_ramp(elapsed_s, s.rate_sweep_s, self.spec.current_a.low, value)
        if self.spec.amplitude_ramp_s:
            value = linear_ramp(
                elapsed_s, self.spec.amplitude_ramp_s, self.spec.current_a.low, value
            )
        if s.am_rate_hz and s.am_depth:
            value *= am_sine(elapsed_s, s.am_rate_hz, s.am_depth)
        if s.gate_rate_hz and s.gate_duty is not None:
            if not square_gate(elapsed_s, s.gate_rate_hz, s.gate_duty):
                return 0.0
        smallest = config.TRIPHASIC_OUTER_AMPLITUDE if self.spec.shape is Shape.TRIPHASIC else 1.0
        # Never play what the capture could not tell from nothing.
        return value if value * smallest >= config.A_DETECTION_FLOOR_A else 0.0

    def _offset_fraction(self, elapsed_s: float) -> float:
        if self.settings.offset_sweep_s:
            return (elapsed_s / self.settings.offset_sweep_s) % 1.0
        return self.spec.phase_offset_deg / 360.0

    def next_burst(self, elapsed_s: float) -> tuple[ChannelPlan, ...]:
        """Plans for the channels that play this cycle (may be empty)."""
        current = self.current(elapsed_s)
        if current <= 0:
            return ()
        event = duration(segments(self.spec.shape, self.settings.width_s))
        window = config.BURST_WINDOW_S
        periods = [1.0 / self._rate(ch, elapsed_s) for ch in config.AWG_CHANNELS]
        limit = min(window, *periods)
        offset = 0.0
        if not self.settings.a2_ratio:
            room = max(limit / config.FRAME_MARGIN - event, 0.0)
            offset = min(self._offset_fraction(elapsed_s) * periods[1], room)
        plans: list[ChannelPlan] = []
        for channel, period in zip(config.AWG_CHANNELS, periods):
            if period <= window:
                repeat = int(window / period + 1e-9)
            else:
                if elapsed_s + 1e-9 < self._due[channel]:
                    continue
                repeat = 1
                self._due[channel] = max(self._due[channel] + period, elapsed_s)
            if self.settings.a2_ratio:
                frame = min(event * config.FRAME_MARGIN, period, window)
            else:
                frame = min((offset + event) * config.FRAME_MARGIN, limit)
            delay = offset if channel == 1 else 0.0
            samples, phases = render_frame(self.spec.shape, self.settings.width_s, delay, frame)
            wait = period - frame if repeat > 1 else 0.0
            plans.append(ChannelPlan(channel, samples, frame, wait, repeat, current, phases))
            self.events[channel] += repeat
        return tuple(plans)


@dataclass(frozen=True)
class BSettings:
    """Operator-chosen Channel B values for one variant."""

    variant: BSpec
    rate_hz: float
    energy_j: float


def default_b_settings(variant: BSpec) -> BSettings:
    return BSettings(variant, variant.rate_hz.low, variant.energy_j.low)


class BScheduler:
    """Decides when the next single strike is due."""

    def __init__(self, settings: BSettings, seed: int = 0) -> None:
        self.settings = settings
        self._random = random.Random(seed)
        self.next_due_s = self._interval()

    def _interval(self) -> float:
        spread = self.settings.variant.interval_s
        if spread:
            return self._random.uniform(spread.low, spread.high)
        return 1.0 / self.settings.rate_hz

    def due(self, elapsed_s: float) -> bool:
        return elapsed_s >= self.next_due_s

    def fired(self, elapsed_s: float) -> None:
        self.next_due_s = elapsed_s + self._interval()


def a_locked_out(
    now_s: float, last_strike_s: float | None, next_strike_s: float | None, lockout_s: float
) -> bool:
    """True when Channel A must stay silent around a Channel B strike."""
    if last_strike_s is not None and now_s - last_strike_s < lockout_s:
        return True
    window = config.BURST_WINDOW_S
    return next_strike_s is not None and next_strike_s - now_s < lockout_s + window
