"""Envelope validation: nothing reaches the generator without passing here."""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

from . import config
from .faults import EnvelopeError
from .programs import ASpec, BSpec, Mode, Program
from .waveforms import (
    Shape,
    duration,
    flux_width,
    net_integral,
    segments,
    square_integral,
)

_SLACK = 1 + 1e-9


@dataclass(frozen=True)
class APoint:
    """Result of validating one Channel A operating point."""

    compliance_v: float
    flux_vs: float
    period_fill: float
    rms_a: float


def compliance_v(current_a: float, load_ohm: float) -> float:
    """Output voltage needed to drive ``current_a`` into the load plus 102 ohm."""
    return current_a * (load_ohm + config.A_SERIES_OHM)


def validate_a_point(
    mode: Mode,
    shape: Shape,
    rate_hz: float,
    width_s: float,
    current_a: float,
    max_load_ohm: float,
) -> APoint:
    """Check one operating point; raise :class:`EnvelopeError` listing breaches."""
    errors: list[str] = []
    if mode is Mode.HI:
        rate_limits = (config.HI_RATE_MIN_HZ, config.HI_RATE_MAX_HZ)
        width_limits = (config.HI_WIDTH_MIN_S, config.HI_WIDTH_MAX_S)
    else:
        rate_limits = (config.LO_RATE_MIN_HZ, config.LO_RATE_MAX_HZ)
        width_limits = (config.LO_WIDTH_MIN_S, config.LO_WIDTH_MAX_S)
    if not rate_limits[0] / _SLACK <= rate_hz <= rate_limits[1] * _SLACK:
        errors.append(f"rate {rate_hz} Hz outside {mode.value} range {rate_limits}")
    if not width_limits[0] / _SLACK <= width_s <= width_limits[1] * _SLACK:
        errors.append(f"width {width_s} s outside {mode.value} range {width_limits}")
    if not config.A_DETECTION_FLOOR_A / _SLACK <= current_a <= config.A_CURRENT_MAX_A * _SLACK:
        errors.append(f"current {current_a} A outside observable range up to 100 mA")
    if max_load_ohm <= 0:
        errors.append("load resistance must be declared and positive")
    if rate_hz <= 0 or width_s <= 0:
        raise EnvelopeError("; ".join(errors))

    parts = segments(shape, width_s)
    volts = compliance_v(current_a, max_load_ohm)
    flux_s = flux_width(parts)
    flux = flux_s * volts / config.A_TURNS_RATIO
    if volts > config.A_COMPLIANCE_MAX_V * _SLACK:
        errors.append(f"compliance {volts:.1f} V above program limit")
    if flux_s > config.A_UNCONDITIONAL_WIDTH_CAP_S * _SLACK:
        if flux > config.A_VOLT_SECOND_LIMIT_VS * _SLACK:
            errors.append(f"V*s {flux * 1e3:.2f} mV*s above core design limit")
        if mode is Mode.HI and volts > config.A_COMPLIANCE_HI_LONG_PULSE_V * _SLACK:
            errors.append(f"Hi width above 1.32 ms needs compliance <= 85 V, got {volts:.1f}")
    else:
        # Below the cap the bound is unconditional: worst drive voltage applies.
        flux = flux_s * config.A_V_PRI_WORST_V
    fill = duration(parts) * rate_hz
    if fill > config.PERIOD_FILL_MAX * _SLACK:
        errors.append(f"phases + gaps fill {fill:.3f} of the period, limit 0.9")
    if abs(net_integral(parts)) > 1e-12:
        errors.append("shape is not charge balanced")
    rms = current_a * math.sqrt(square_integral(parts) * rate_hz)
    if rms > config.A_OUTPUT_FUSE_RMS_A * _SLACK:
        errors.append(f"RMS {rms * 1e3:.1f} mA above the 63 mA output fuse")
    if errors:
        raise EnvelopeError("; ".join(errors))
    return APoint(volts, flux, fill, rms)


def duty(shape: Shape, width_s: float, rate_hz: float) -> float:
    """Fraction of each period spent in non-zero phases."""
    return sum(p.duration_s for p in segments(shape, width_s) if p.amplitude) * rate_hz


def _validate_a_spec(spec: ASpec, rate: float, width: float, current: float, load: float) -> list[APoint]:
    rates = [rate]
    if spec.a2_rate_ratio and spec.a2_ratio_rate_hz and rate in spec.a2_ratio_rate_hz:
        rates.append(rate * spec.a2_rate_ratio)
    points = []
    for channel_rate in rates:
        points.append(validate_a_point(spec.mode, spec.shape, channel_rate, width, current, load))
        if spec.duty_below is not None and duty(spec.shape, width, channel_rate) >= spec.duty_below:
            raise EnvelopeError(f"duty at or above program limit {spec.duty_below}")
    return points


def validate_a_settings(
    spec: ASpec, rate_hz: float, width_s: float, current_a: float, max_load_ohm: float
) -> list[APoint]:
    """Check chosen settings against the program's ranges and the envelopes."""
    for label, value, allowed in (
        ("rate", rate_hz, spec.rate_hz),
        ("width", width_s, spec.width_s),
        ("current", current_a, spec.current_a),
    ):
        if value not in allowed:
            raise EnvelopeError(f"{label} {value} outside program range {allowed}")
    return _validate_a_spec(spec, rate_hz, width_s, current_a, max_load_ohm)


def allowed_banks() -> tuple[float, ...]:
    """Every bank value the selector positions can make, up to 6.5 nF."""
    banks = {
        round(sum(combo), 15)
        for count in range(1, len(config.B_BANK_POSITIONS_F) + 1)
        for combo in itertools.combinations(config.B_BANK_POSITIONS_F, count)
    }
    return tuple(sorted(b for b in banks if b <= config.B_BANK_MAX_F * _SLACK))


def storage_voltage(energy_j: float, bank_f: float) -> float:
    """Open-circuit storage voltage for ``energy_j`` in ``bank_f``."""
    return math.sqrt(2.0 * energy_j / bank_f)


@dataclass(frozen=True)
class BPoint:
    """Result of validating one Channel B operating point."""

    storage_v: float
    worst_energy_j: float


def validate_b_point(rate_hz: float | None, energy_j: float, bank_f: float) -> BPoint:
    """Check one Channel B point (``rate_hz`` None means a single shot)."""
    errors: list[str] = []
    if not any(math.isclose(bank_f, b, rel_tol=1e-9) for b in allowed_banks()):
        errors.append(f"bank {bank_f * 1e9:.2f} nF is not a selector value <= 6.5 nF")
    if rate_hz is not None and not (
        config.B_RATE_MIN_HZ / _SLACK <= rate_hz <= config.B_RATE_MAX_HZ * _SLACK
    ):
        errors.append(f"B rate {rate_hz} Hz outside 0.05-30 Hz")
    if not config.B_ENERGY_MIN_J / _SLACK <= energy_j <= config.B_ENERGY_NOMINAL_MAX_J * _SLACK:
        errors.append(f"energy {energy_j * 1e3:.3f} mJ outside 0.05-7.3 mJ nominal")
    if energy_j <= 0 or bank_f <= 0:
        raise EnvelopeError("; ".join(errors) or "energy and bank must be positive")
    volts = storage_voltage(energy_j, bank_f)
    if not config.B_STORAGE_MIN_V / _SLACK <= volts <= config.B_STORAGE_MAX_V * _SLACK:
        errors.append(f"storage {volts:.0f} V outside 300-1500 V")
    worst_volts = min(volts * (1 + config.B_PREFIRE_TOLERANCE), config.B_CLAMP_WORST_V)
    worst = 0.5 * bank_f * (1 + config.B_BANK_TOLERANCE) * worst_volts**2
    if worst > config.B_ENERGY_ABSOLUTE_MAX_J * _SLACK:
        errors.append(f"tolerance worst case {worst * 1e3:.2f} mJ above 8.9 mJ")
    if errors:
        raise EnvelopeError("; ".join(errors))
    return BPoint(volts, worst)


def validate_b_settings(spec: BSpec, rate_hz: float, energy_j: float) -> BPoint:
    """Check chosen settings against a B variant's ranges and the envelopes."""
    if rate_hz not in spec.rate_hz or energy_j not in spec.energy_j:
        raise EnvelopeError(f"rate or energy outside the {spec.name} ranges")
    return validate_b_point(rate_hz, energy_j, spec.bank_f)


def validate_program(program: Program, max_load_ohm: float) -> list[APoint | BPoint]:
    """Validate every corner of a program's parameter box at the declared load."""
    results: list[APoint | BPoint] = []
    spec = program.a
    if spec is not None:
        rates = set(spec.rate_hz.corners())
        if spec.a2_ratio_rate_hz:
            rates.update(spec.a2_ratio_rate_hz.corners())
        for rate, width, current in itertools.product(
            sorted(rates), spec.width_s.corners(), spec.current_a.corners()
        ):
            results.extend(_validate_a_spec(spec, rate, width, current, max_load_ohm))
    for variant in program.b:
        for rate, energy in itertools.product(
            variant.rate_hz.corners(), variant.energy_j.corners()
        ):
            results.append(validate_b_settings(variant, rate, energy))
    if program.mixed and program.lockout_s < config.B_LOCKOUT_S:
        raise EnvelopeError("mixed programs need the A/B sequential lockout")
    return results
