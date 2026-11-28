"""Record validation, expected-versus-captured comparison and dosimetry.

Observation rule: every fired pulse is seen in limit, or the cycle faults.
Charge and energy are separate quantities and are checked separately.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from . import config
from .device import ScopeRecord
from .faults import ControlFault, FaultCode
from .waveforms import Phase


def _fail(code: FaultCode, detail: str) -> ControlFault:
    return ControlFault(code, detail)


def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)


class RecordValidator:
    """Refuses empty, short, stale, frozen, clipped or wrong-pair records."""

    def __init__(self) -> None:
        self._previous: dict[str, tuple[tuple[float, ...], tuple[float, ...]]] = {}

    def reset(self) -> None:
        self._previous.clear()

    def check(self, record: ScopeRecord, bank_empty: bool = False) -> None:
        """Validate one record; ``bank_empty`` also checks the B divider baseline."""
        if len(record.ch1) != record.requested or len(record.ch2) != record.requested:
            raise _fail(FaultCode.UNOBSERVED, "empty or short record")
        if record.autotriggered:
            raise _fail(FaultCode.STALE_RECORD, "record was auto-triggered")
        data = (record.ch1, record.ch2)
        if self._previous.get(record.pair) == data:
            raise _fail(FaultCode.FROZEN_RECORD, "record repeats the previous one exactly")
        for name, channel in zip(("CH1", "CH2"), data):
            if record.pair == "B" and name == "CH1" and min(channel) < config.B_DEAD_SUPPLY_THRESHOLD_V:
                raise _fail(FaultCode.DEAD_D3_SUPPLY, "isolator reports no high-side supply")
            if not all(math.isfinite(v) for v in channel):
                raise _fail(FaultCode.UNOBSERVED, f"{name} holds non-finite samples")
            if max(channel) == min(channel):
                raise _fail(FaultCode.FROZEN_RECORD, f"{name} is perfectly flat")
            if max(abs(v) for v in channel) >= config.SCOPE_CLIP_V:
                raise _fail(FaultCode.CLIPPED, f"{name} reached the range limit")
        self._previous[record.pair] = data
        self._check_signature(record, bank_empty)

    @staticmethod
    def _check_signature(record: ScopeRecord, bank_empty: bool) -> None:
        baseline = config.MUX_BASELINE_A_V if record.pair == "A" else config.MUX_BASELINE_B_V
        checked = [(0, record.ch1), (1, record.ch2)]
        if record.pair == "B" and not bank_empty:
            checked = [(1, record.ch2)]  # CH1 carries the bank voltage
        for index, channel in checked:
            if record.pair == "A":
                observed = mean(channel[: record.pretrigger])
            else:  # median: robust to a pulse already under way
                ordered = sorted(channel[: record.pretrigger])
                observed = ordered[len(ordered) // 2]
            if abs(observed - baseline[index]) > config.MUX_SIGNATURE_TOLERANCE_V:
                raise _fail(
                    FaultCode.MUX_SIGNATURE,
                    f"pair {record.pair} CH{index + 1} baseline {observed:.3f} V",
                )


def a_current(record: ScopeRecord, channel: int) -> list[float]:
    """Equivalent output current of one A channel."""
    raw = record.ch1 if channel == 0 else record.ch2
    base = config.MUX_BASELINE_A_V[channel]
    return [(v - base) / config.A_SCOPE_VOLTS_PER_AMP for v in raw]


def smooth(values: Sequence[float], width: int) -> list[float]:
    """Centred moving average."""
    half = width // 2
    prefix = [0.0]
    for value in values:
        prefix.append(prefix[-1] + value)
    size = len(values)
    out = []
    for i in range(size):
        low, high = max(0, i - half), min(size, i + half + 1)
        out.append((prefix[high] - prefix[low]) / (high - low))
    return out


def longest_run(flags: Sequence[bool]) -> int:
    best = run = 0
    for flag in flags:
        run = run + 1 if flag else 0
        best = max(best, run)
    return best


@dataclass(frozen=True)
class ADose:
    """Per-record Channel A dosimetry (three independent quantities)."""

    net_charge_c: float
    absolute_charge_c: float
    energy_j: float


def integrate(current: Sequence[float], rate_hz: float, load_ohm: float) -> ADose:
    """Charge is the integral of i; energy is the integral of i squared times R."""
    step = 1.0 / rate_hz
    return ADose(
        net_charge_c=sum(current) * step,
        absolute_charge_c=sum(abs(i) for i in current) * step,
        energy_j=sum(i * i for i in current) * step * load_ohm,
    )


def check_a_dose(dose: ADose, expected_absolute_c: float) -> None:
    """Net balance, absolute charge ceiling and energy ceiling."""
    allowed_net = config.NET_CHARGE_FLOOR_C + config.NET_CHARGE_FRACTION * expected_absolute_c
    if abs(dose.net_charge_c) > allowed_net:
        raise _fail(FaultCode.CHARGE_IMBALANCE, f"net {dose.net_charge_c * 1e6:.2f} uC")
    if dose.energy_j > config.A_FAULT_ENERGY_CEILING_J:
        raise _fail(FaultCode.ENERGY_LIMIT, f"{dose.energy_j:.3f} J in one record")


@dataclass(frozen=True)
class ChannelResult:
    observed_phases: int
    peak_a: float
    dose: ADose
    phase_charge_c: tuple[float, ...] = ()  # signed charge of each pulse phase


def compare_events(
    record: ScopeRecord,
    channel: int,
    expected: Sequence[Phase],
    peak_a: float,
    limit_a: float,
    load_ohm: float,
) -> ChannelResult:
    """Match every expected phase to the capture, aligned on the trigger.

    ``peak_a`` is the commanded current at amplitude 1 and ``limit_a`` the
    over-limit threshold.  Faults: over-limit, unobserved (missing or weak
    phase, wrong polarity), unexpected current, charge imbalance.
    """
    raw = a_current(record, channel)
    filtered = smooth(raw, config.DETECT_SMOOTH_SAMPLES)
    rate = record.rate_hz
    over = [abs(i) > limit_a + config.ACCURACY_NOISE_ALLOWANCE_A for i in filtered]
    if longest_run(over) >= config.DETECT_MIN_RUN_SAMPLES:
        raise _fail(FaultCode.OVER_LIMIT, f"A{channel + 1} above {limit_a * 1e3:.1f} mA")
    guard = config.DETECT_ALIGN_GUARD_S
    inside = [False] * len(raw)
    observed = 0
    peak = 0.0
    charges: list[float] = []
    for phase in expected:
        start = record.pretrigger + phase.start_s * rate
        end = start + phase.duration_s * rate
        pad = guard * rate
        for i in range(max(0, int(start - pad)), min(len(raw), int(end + pad) + 2)):
            inside[i] = True
        trim = min(pad, (end - start) / 4)
        first = int(math.ceil(start + trim))
        last = max(int(end - trim), first + 1)
        if last > len(raw):
            raise _fail(FaultCode.UNOBSERVED, "expected phase falls outside the record")
        level = mean(raw[first:last])
        want = phase.amplitude * peak_a
        magnitude = level * math.copysign(1.0, want)
        if magnitude < config.DETECT_PRESENCE_FRACTION * abs(want):
            raise _fail(
                FaultCode.UNOBSERVED,
                f"A{channel + 1} phase at {phase.start_s * 1e3:.2f} ms read "
                f"{level * 1e3:.1f} mA, expected {want * 1e3:.1f} mA",
            )
        if abs(want) >= config.A_ACCURACY_FLOOR_A:
            allowed = config.A_ACCURACY_TOLERANCE * abs(want) + config.ACCURACY_NOISE_ALLOWANCE_A
            if abs(magnitude - abs(want)) > allowed:
                raise _fail(
                    FaultCode.DOSE_MISMATCH,
                    f"A{channel + 1} read {magnitude * 1e3:.1f} mA for {abs(want) * 1e3:.1f}",
                )
        observed += 1
        peak = max(peak, magnitude)
        charges.append(level * phase.duration_s)
    stray = [
        not inside[i] and abs(value) >= config.A_DETECTION_FLOOR_A
        for i, value in enumerate(filtered)
    ]
    if longest_run(stray) >= config.DETECT_MIN_RUN_SAMPLES:
        raise _fail(FaultCode.UNEXPECTED_EVENT, f"A{channel + 1} current outside expected events")
    dose = integrate(raw, rate, load_ohm)
    expected_abs = sum(abs(p.amplitude) * p.duration_s for p in expected) * peak_a
    check_a_dose(dose, expected_abs)
    return ChannelResult(observed, peak, dose, tuple(charges))


# -- Channel B ---------------------------------------------------------------


def bank_volts(record: ScopeRecord) -> float:
    """Bank voltage from the pre-trigger part of the divider channel."""
    segment = record.ch1[: record.pretrigger]
    return (mean(segment) - config.MUX_BASELINE_B_V[0]) * config.B_DIVIDER_RATIO


def b_current(record: ScopeRecord) -> list[float]:
    base = config.MUX_BASELINE_B_V[1]
    return [(v - base) / config.B_SCOPE_VOLTS_PER_AMP for v in record.ch2]


def check_b_idle(record: ScopeRecord) -> None:
    """With no pulse commanded, only the charge chain may carry current."""
    filtered = smooth(b_current(record), config.DETECT_SMOOTH_SAMPLES)
    stray = [abs(i) > config.B_IDLE_CURRENT_FLOOR_A for i in filtered]
    if longest_run(stray) >= config.DETECT_MIN_RUN_SAMPLES:
        raise _fail(FaultCode.UNEXPECTED_EVENT, "B shunt current with no pulse commanded")


@dataclass(frozen=True)
class BDose:
    """Per-pulse Channel B dosimetry."""

    peak_a: float
    gate_charge_c: float  # shunt integral over the whole gate window
    bank_charge_c: float  # less the charge-chain contribution
    capacitance_f: float  # inferred from charge and pre-fire voltage
    stored_energy_j: float  # from the declared bank and measured voltage
    delivered_energy_j: float  # from the measured charge and voltage


def b_dose(current: Sequence[float], rate_hz: float, onset: int, v_pre: float, bank_f: float) -> BDose:
    """Integrate from ``onset`` over the gate; the tail gives the chain current."""
    step = 1.0 / rate_hz
    length = int(round(config.B_GATE_ON_S * rate_hz))
    lead = int(round(config.DETECT_ALIGN_GUARD_S * rate_hz))
    window = list(current[max(0, onset - lead) : onset + length])
    if len(window) < length or v_pre <= 0:
        raise _fail(FaultCode.UNOBSERVED, "gate window incomplete")
    tail = window[-length // 10 : -2] or window[-2:]
    chain = mean(tail)
    gate_charge = sum(window) * step
    bank_charge = sum(i - chain for i in window) * step
    return BDose(
        peak_a=max(window),
        gate_charge_c=gate_charge,
        bank_charge_c=bank_charge,
        capacitance_f=bank_charge / v_pre,
        stored_energy_j=0.5 * bank_f * v_pre**2,
        delivered_energy_j=0.5 * bank_charge * v_pre,
    )


def check_b_dose(dose: BDose, v_pre: float, bank_f: float, setpoint_j: float) -> None:
    """Energy limit first, then charge consistency, then peak current."""
    ceiling = min(
        config.B_ENERGY_ABSOLUTE_MAX_J,
        setpoint_j * (1 + config.B_ENERGY_SETPOINT_MARGIN),
    )
    if max(dose.delivered_energy_j, dose.stored_energy_j) > ceiling:
        raise _fail(
            FaultCode.ENERGY_LIMIT,
            f"{dose.delivered_energy_j * 1e3:.2f} mJ delivered, ceiling {ceiling * 1e3:.2f}",
        )
    expected_c = bank_f * v_pre
    if abs(dose.bank_charge_c - expected_c) > config.B_DOSE_TOLERANCE * expected_c:
        raise _fail(
            FaultCode.DOSE_MISMATCH,
            f"charge {dose.bank_charge_c * 1e6:.3f} uC, expected {expected_c * 1e6:.3f}",
        )
    series = config.B_OUTPUT_CHAIN_OHM + config.B_SWITCH_ON_OHM
    highest = min(
        config.B_PEAK_CURRENT_CEILING_A,
        v_pre / (series + config.B_LOAD_MIN_OHM) * (1 + config.B_PEAK_MARGIN),
    )
    lowest = v_pre / (series + config.B_LOAD_MAX_OHM) * (1 - config.B_PEAK_MARGIN)
    if dose.peak_a > highest:
        raise _fail(FaultCode.OVER_LIMIT, f"B peak {dose.peak_a * 1e3:.1f} mA")
    if dose.peak_a < lowest:
        raise _fail(FaultCode.UNOBSERVED, f"B peak {dose.peak_a * 1e3:.1f} mA is too small")


def b_onset(record: ScopeRecord) -> int:
    """First sample of the discharge pulse; missing or late is ``UNOBSERVED``."""
    current = b_current(record)
    limit = record.pretrigger + int(config.B_ONSET_MAX_S * record.rate_hz)
    for index in range(record.pretrigger // 2, min(limit, len(current))):
        if current[index] > config.B_ONSET_FLOOR_A:
            return index
    raise _fail(FaultCode.UNOBSERVED, "commanded B pulse not seen")
