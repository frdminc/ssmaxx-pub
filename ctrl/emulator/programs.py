"""The ten named programs of build bible section 8 as data.

Ranges the bible does not state are marked ``assumed`` and sit inside the
channel envelopes.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from . import config
from .waveforms import Shape


class Mode(Enum):
    """Channel A envelope mode."""

    HI = "hi"
    LO = "lo"


@dataclass(frozen=True)
class Range:
    """Closed parameter range."""

    low: float
    high: float

    def __contains__(self, value: object) -> bool:
        if not isinstance(value, (int, float)):
            return False
        slack = 1e-9 * max(abs(self.low), abs(self.high), 1e-12)
        return self.low - slack <= value <= self.high + slack

    def corners(self) -> tuple[float, ...]:
        """The distinct end points."""
        return (self.low,) if self.low == self.high else (self.low, self.high)


def fixed(value: float) -> Range:
    """A degenerate range."""
    return Range(value, value)


@dataclass(frozen=True)
class ASpec:
    """Channel A part of a program (currents are peak, output referred)."""

    mode: Mode
    shape: Shape
    rate_hz: Range
    width_s: Range
    current_a: Range
    am_rate_hz: Range | None = None
    am_depth: Range | None = None
    gate_rate_hz: Range | None = None
    gate_duty: Range | None = None
    phase_offset_deg: float = 0.0
    offset_sweep_s: Range | None = None  # 0-360 degrees over this long
    a2_rate_ratio: float | None = None  # optional variant: A2 = ratio x A1
    a2_ratio_rate_hz: Range | None = None  # A1 rates legal for that variant
    rate_sweep_s: Range | None = None  # rate ramps low -> high over this long
    amplitude_ramp_s: float = 0.0
    duty_below: float | None = None
    auto_off_s: Range | None = None
    detection_only: bool = False


@dataclass(frozen=True)
class BSpec:
    """One Channel B variant: energy per pulse from a fixed bank."""

    name: str
    rate_hz: Range
    energy_j: Range
    bank_f: float
    interval_s: Range | None = None  # irregular single strikes


@dataclass(frozen=True)
class Program:
    """A named section 8 program."""

    number: int
    name: str
    a: ASpec | None = None
    b: tuple[BSpec, ...] = ()
    lockout_s: float = 0.0

    @property
    def mixed(self) -> bool:
        """True when A and B are both used."""
        return self.a is not None and bool(self.b)


_FULL_A = Range(config.A_DETECTION_FLOOR_A, config.A_CURRENT_MAX_A)
_BANK_SMALL = config.B_BANK_POSITIONS_F[0]
_BANK_WHIP = config.B_BANK_POSITIONS_F[0] + config.B_BANK_POSITIONS_F[1]

_WAVES = ASpec(
    mode=Mode.HI,
    shape=Shape.TRIPHASIC,
    rate_hz=Range(30, 120),
    width_s=Range(100e-6, 400e-6),
    current_a=_FULL_A,
    am_rate_hz=Range(0.5, 3),
    am_depth=Range(0.30, 0.80),
    phase_offset_deg=90.0,
)

PROGRAMS: dict[int, Program] = {
    program.number: program
    for program in (
        Program(1, "Waves", a=_WAVES),
        Program(
            2,
            "Throb",
            a=ASpec(
                mode=Mode.LO,
                shape=Shape.BIPHASIC,
                rate_hz=Range(4, 10),
                width_s=Range(500e-6, 1000e-6),
                current_a=Range(0.020, 0.080),
                duty_below=0.20,
            ),
        ),
        Program(
            3,
            "Climb",
            a=ASpec(
                mode=Mode.HI,
                shape=Shape.BIPHASIC,  # assumed
                rate_hz=Range(20, 800),
                width_s=Range(100e-6, 300e-6),
                current_a=Range(0.010, 0.080),  # 10-80 % of 100 mA
                rate_sweep_s=Range(30, 300),
            ),
        ),
        Program(
            4,
            "Tremolo",
            a=ASpec(
                mode=Mode.HI,
                shape=Shape.BIPHASIC,  # assumed
                rate_hz=Range(80, 150),
                width_s=Range(100e-6, 300e-6),
                current_a=_FULL_A,
                gate_rate_hz=Range(4, 8),
                gate_duty=Range(0.20, 0.80),
            ),
        ),
        Program(
            5,
            "Thruster",
            a=ASpec(
                mode=Mode.LO,
                shape=Shape.RECOVERY,
                rate_hz=Range(2, 6),
                width_s=Range(800e-6, 2000e-6),
                current_a=_FULL_A,  # assumed
            ),
        ),
        Program(
            6,
            "First Contact",
            a=ASpec(
                mode=Mode.HI,
                shape=Shape.BIPHASIC,
                rate_hz=fixed(20),
                width_s=fixed(50e-6),
                current_a=Range(0.010, 0.020),
                detection_only=True,
            ),
        ),
        Program(
            7,
            "Stereo Drift",
            a=ASpec(
                mode=Mode.HI,
                shape=Shape.BIPHASIC,  # assumed
                rate_hz=Range(50, 150),
                width_s=Range(100e-6, 300e-6),  # assumed
                current_a=_FULL_A,  # assumed
                offset_sweep_s=Range(10, 60),
                a2_rate_ratio=1.5,
                a2_ratio_rate_hz=Range(50, 100),
            ),
        ),
        Program(
            8,
            "Whip / Crack",
            b=(
                BSpec("whip", Range(1, 3), Range(0.79e-3, 3.6e-3), _BANK_WHIP),
                BSpec("crack", Range(1, 3), Range(3.0e-3, 7.3e-3), config.B_BANK_MAX_F),
            ),
        ),
        Program(
            9,
            "Combo / Edge-Tease",
            a=_WAVES,
            b=(
                # The bible fixes no Combo bank; 6.5 nF covers 2-7.3 mJ (assumed).
                BSpec(
                    "combo",
                    Range(config.B_RATE_MIN_HZ, config.B_COMBO_RATE_MAX_HZ),
                    Range(2.0e-3, 7.3e-3),
                    config.B_BANK_MAX_F,
                ),
                BSpec(
                    "edge-tease",
                    Range(1 / 15, 1 / 5),
                    Range(config.B_ENERGY_MIN_J, 0.5e-3),
                    _BANK_SMALL,
                    interval_s=Range(5, 15),
                ),
            ),
            lockout_s=config.B_LOCKOUT_S,
        ),
        Program(
            10,
            "Pulse-Rhythm",
            a=ASpec(
                mode=Mode.LO,
                shape=Shape.BIPHASIC_PAIR,
                rate_hz=Range(1, 20),
                width_s=Range(1e-3, 3.8e-3),
                current_a=Range(0.010, 0.060),
                amplitude_ramp_s=10.0,
                auto_off_s=Range(15 * 60, 30 * 60),
            ),
        ),
    )
}
