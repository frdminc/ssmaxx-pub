"""Every armable program runs on the healthy simulated bench."""

from __future__ import annotations

import pytest

from conftest import Bench
from emulator import config
from emulator.controller import State
from emulator.faults import ArmRefused
from emulator.programs import PROGRAMS


@pytest.mark.parametrize("number", [1, 2, 3, 4, 5, 6, 7, 10])
def test_a_programs_run_and_stop(bench: Bench, number: int) -> None:
    bench.arm(number)
    bench.cycles(30)
    assert bench.controller.totals.a_phases > 0
    report = bench.controller.stop()
    assert report.alarms == []
    bench.assert_safe()


@pytest.mark.parametrize("variant", [0, 1])
def test_b_program_strikes_with_expected_dose(bench: Bench, variant: int) -> None:
    from emulator.scheduler import default_b_settings

    settings = default_b_settings(PROGRAMS[8].b[variant])
    bench.arm(8, b=settings)
    bench.cycles(60)
    totals = bench.controller.totals
    assert totals.b_pulses >= 1
    assert totals.b_energy_j / totals.b_pulses == pytest.approx(settings.energy_j, rel=0.15)
    assert max(bench.board.gate_widths) <= config.B_GATE_CAP_S
    assert bench.controller.stop().alarms == []
    bench.assert_safe()


def test_mixed_program_is_refused_at_arm(bench: Bench) -> None:
    with pytest.raises(ArmRefused):
        bench.controller.start_program(9)
    assert bench.controller.state is State.SAFE
    assert not bench.board.edges
