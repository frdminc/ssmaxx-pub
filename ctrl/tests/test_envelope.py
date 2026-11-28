"""Per-program envelope validation, with the bible's numbers restated here.

The literals are deliberate: these tests recompute the rules independently of
``emulator.config``.
"""

from __future__ import annotations

import itertools

import pytest

from emulator.envelope import validate_a_point, validate_b_point, validate_program
from emulator.faults import EnvelopeError
from emulator.programs import PROGRAMS, ASpec, Mode
from emulator.scheduler import AScheduler, ASettings, check_a_settings, default_a_settings
from emulator.waveforms import Shape, net_integral, segments

LOAD = 750.0
A_PROGRAMS = [n for n, p in PROGRAMS.items() if p.a]
B_PROGRAMS = [n for n, p in PROGRAMS.items() if p.b]
PHASE_COUNT_WIDTHS = {  # (total duration in widths, extra seconds)
    Shape.BIPHASIC: (2, 0.0),
    Shape.TRIPHASIC: (3, 0.0),
    Shape.RECOVERY: (2, 0.0),
    Shape.BIPHASIC_PAIR: (4, 1e-3),
}


def corners(spec: ASpec) -> list[tuple[float, float, float]]:
    rates = set(spec.rate_hz.corners())
    if spec.a2_ratio_rate_hz:
        rates |= {r * 1.5 for r in spec.a2_ratio_rate_hz.corners()}
    return list(itertools.product(rates, spec.width_s.corners(), spec.current_a.corners()))


def test_there_are_ten_programs() -> None:
    assert sorted(PROGRAMS) == list(range(1, 11))


@pytest.mark.parametrize("number", sorted(PROGRAMS))
def test_program_is_inside_the_envelopes(number: int) -> None:
    assert validate_program(PROGRAMS[number], LOAD)


@pytest.mark.parametrize("number", A_PROGRAMS)
def test_a_corners_obey_current_volt_second_and_period_rules(number: int) -> None:
    spec = PROGRAMS[number].a
    assert spec
    for rate, width, current in corners(spec):
        count, extra = PHASE_COUNT_WIDTHS[spec.shape]
        assert (count * width + extra) * rate <= 0.9 + 1e-9, "phases + gaps <= 0.9 T"
        assert current <= 0.100 + 1e-12
        volts = current * (LOAD + 102)
        assert volts <= 150
        if width > 1.32e-3:
            assert width * volts / 18.25 <= 17.7e-3, "V*s design limit"
            if spec.mode is Mode.HI:
                assert volts <= 85
        assert abs(net_integral(segments(spec.shape, width))) < 1e-12


@pytest.mark.parametrize("number", B_PROGRAMS)
def test_b_corners_obey_voltage_energy_and_bank_rules(number: int) -> None:
    for variant in PROGRAMS[number].b:
        assert variant.bank_f <= 6.5e-9 + 1e-15
        for energy in variant.energy_j.corners():
            volts = (2 * energy / variant.bank_f) ** 0.5
            assert 300 - 1e-6 <= volts <= 1500 + 1e-6
            assert 0.5 * 1.1 * variant.bank_f * min(1.05 * volts, 1575) ** 2 <= 8.9e-3


def test_volt_second_boundary_moves_with_load() -> None:
    point = (Mode.LO, Shape.BIPHASIC, 5.0, 3.8e-3, 0.060)
    validate_a_point(*point, 1300.0)
    with pytest.raises(EnvelopeError, match="V\\*s"):
        validate_a_point(*point, 1320.0)


def test_width_up_to_the_unconditional_cap_ignores_volt_seconds() -> None:
    validate_a_point(Mode.LO, Shape.BIPHASIC, 5.0, 1.32e-3, 0.100, 1390.0)
    with pytest.raises(EnvelopeError):
        validate_a_point(Mode.LO, Shape.BIPHASIC, 5.0, 3.0e-3, 0.100, 1390.0)


@pytest.mark.parametrize(
    ("point", "message"),
    [
        ((Mode.HI, Shape.TRIPHASIC, 800.0, 400e-6, 0.02, LOAD), "0.9"),
        ((Mode.HI, Shape.BIPHASIC, 100.0, 200e-6, 0.101, LOAD), "current"),
        ((Mode.HI, Shape.BIPHASIC, 100.0, 200e-6, 0.100, 1500.0), "compliance"),
        ((Mode.HI, Shape.BIPHASIC, 4001.0, 50e-6, 0.02, LOAD), "rate"),
        ((Mode.HI, Shape.BIPHASIC, 100.0, 2e-3, 0.100, LOAD), "85 V"),
        ((Mode.HI, Shape.BIPHASIC, 100.0, 2.1e-3, 0.02, LOAD), "width"),
        ((Mode.HI, Shape.BIPHASIC, 800.0, 400e-6, 0.100, LOAD), "RMS"),
    ],
)
def test_channel_a_refusals(
    point: tuple[Mode, Shape, float, float, float, float], message: str
) -> None:
    with pytest.raises(EnvelopeError, match=message):
        validate_a_point(*point)


@pytest.mark.parametrize(
    ("rate", "energy", "bank"),
    [
        (1.0, 7.4e-3, 6.5e-9),  # above nominal energy
        (1.0, 7.0e-3, 3.3e-9),  # above 1500 V
        (1.0, 0.05e-3, 6.5e-9),  # below 300 V
        (1.0, 1.0e-3, 7.0e-9),  # not a selector value
        (31.0, 1.0e-3, 3.3e-9),  # too fast
    ],
)
def test_channel_b_refusals(rate: float, energy: float, bank: float) -> None:
    with pytest.raises(EnvelopeError):
        validate_b_point(rate, energy, bank)


def test_settings_outside_a_program_are_refused() -> None:
    spec = PROGRAMS[6].a
    assert spec
    good = default_a_settings(spec)
    check_a_settings(spec, good, LOAD)
    with pytest.raises(EnvelopeError):
        check_a_settings(spec, ASettings(good.rate_hz, good.width_s, 0.050), LOAD)
    with pytest.raises(EnvelopeError):
        check_a_settings(spec, ASettings(20, 50e-6, 0.015, am_rate_hz=1, am_depth=0.5), LOAD)


def strongest(spec: ASpec, ratio: bool) -> ASettings:
    base = default_a_settings(spec)
    rate = spec.a2_ratio_rate_hz.high if ratio and spec.a2_ratio_rate_hz else spec.rate_hz.high
    return ASettings(
        rate_hz=rate,
        width_s=spec.width_s.high,
        current_a=spec.current_a.high,
        am_rate_hz=spec.am_rate_hz.high if spec.am_rate_hz else None,
        am_depth=spec.am_depth.high if spec.am_depth else None,
        gate_rate_hz=base.gate_rate_hz,
        gate_duty=base.gate_duty,
        rate_sweep_s=base.rate_sweep_s,
        offset_sweep_s=base.offset_sweep_s,
        a2_ratio=ratio,
        auto_off_s=base.auto_off_s,
    )


@pytest.mark.parametrize(
    ("number", "ratio"), [(n, False) for n in A_PROGRAMS] + [(7, True)]
)
def test_every_scheduled_burst_stays_inside_its_settings(number: int, ratio: bool) -> None:
    spec = PROGRAMS[number].a
    assert spec
    choices = [strongest(spec, ratio)] if ratio else [default_a_settings(spec), strongest(spec, ratio)]
    for settings in choices:
        check_a_settings(spec, settings, LOAD)
        scheduler = AScheduler(spec, settings)
        for tick in range(1500):
            for plan in scheduler.next_burst(tick * 0.04):
                assert 0 < plan.amplitude_a <= settings.current_a + 1e-12
                assert abs(sum(plan.samples)) < 1e-9
                assert max(abs(v) for v in plan.samples) <= 1
                assert plan.samples[-1] == 0
                period = plan.wait_s + plan.run_s
                assert plan.repeat == 1 or plan.repeat * period <= 0.030 + 1e-9
                assert all(p.duration_s <= settings.width_s + 1e-9 for p in plan.phases)
        assert sum(scheduler.events) > 0
