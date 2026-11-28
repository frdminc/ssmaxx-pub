"""The section 7 EMULATOR matrix: every injected fault faults or alarms."""

from __future__ import annotations

from collections.abc import Callable

import pytest

from conftest import Bench, make_bench
from emulator import config
from emulator.controller import Action, State
from emulator.faults import ControlFault, FaultCode, NotArmed
from emulator.observe import BDose, check_b_dose, integrate
from sim_board import SimBoard

F = FaultCode


def running(number: int, cycles: int = 8) -> Bench:
    bench = make_bench()
    bench.arm(number)
    bench.cycles(cycles)
    return bench


def charged_b(cycles: int = 12) -> Bench:
    """Program 8 with the bank up and no strike yet."""
    bench = running(8, cycles)
    assert bench.board.bank_v > 500 and bench.controller.totals.b_pulses == 0
    return bench


def arm_fault(bench: Bench, number: int) -> FaultCode:
    with pytest.raises(ControlFault) as caught:
        bench.arm(number)
    bench.assert_safe()
    return caught.value.code


def set_flag(name: str, value: object = True) -> Callable[[SimBoard], None]:
    return lambda board: setattr(board, name, value)


# -- faults injected while running -----------------------------------------


@pytest.mark.parametrize(
    ("number", "inject", "expected"),
    [
        pytest.param(1, set_flag("never_done"), {F.UNOBSERVED}, id="stuck-trigger-scope"),
        pytest.param(1, set_flag("awg_never_starts"), {F.UNOBSERVED}, id="stuck-trigger-awg"),
        pytest.param(8, set_flag("b_switch_stuck"), {F.BANK_CHARGE_TIMEOUT}, id="stuck-b-switch"),
        pytest.param(1, set_flag("empty"), {F.UNOBSERVED}, id="missing-readback-empty"),
        pytest.param(1, set_flag("dead_output", 1), {F.UNOBSERVED}, id="missing-readback-a2"),
        pytest.param(1, set_flag("master", False), {F.UNOBSERVED}, id="master-dropped"),
        pytest.param(1, set_flag("stuck_open"), {F.UNOBSERVED}, id="contacts-read-zero"),
        pytest.param(1, set_flag("latch"), {F.SCR_LATCH}, id="latch-trip"),
        pytest.param(1, set_flag("panic"), {F.PANIC}, id="panic"),
        pytest.param(1, set_flag("freeze"), {F.FROZEN_RECORD}, id="frozen-replay"),
        pytest.param(1, set_flag("flat"), {F.FROZEN_RECORD}, id="frozen-flat"),
        pytest.param(1, set_flag("clip"), {F.CLIPPED}, id="clipped"),
        pytest.param(
            1, set_flag("mux_stuck", config.MUX_ADDRESS_B), {F.MUX_SIGNATURE}, id="wrong-mux-b"
        ),
        pytest.param(1, set_flag("mux_stuck", 1), {F.MUX_SIGNATURE}, id="wrong-mux-open"),
        pytest.param(
            8, set_flag("mux_stuck", config.MUX_ADDRESS_A), {F.MUX_SIGNATURE}, id="wrong-mux-a"
        ),
        pytest.param(8, set_flag("dead_supply"), {F.DEAD_D3_SUPPLY}, id="dead-isolator-supply"),
        pytest.param(8, set_flag("divider_open"), {F.BANK_CHARGE_TIMEOUT}, id="open-divider"),
        pytest.param(8, set_flag("bank_runaway"), {F.BANK_OVERVOLTAGE}, id="overvoltage"),
        pytest.param(8, set_flag("stuck_open"), {F.UNOBSERVED}, id="b-contacts-read-zero"),
        pytest.param(8, set_flag("bank_scale", 0.5), {F.DOSE_MISMATCH}, id="bank-half-fitted"),
    ],
)
def test_running_fault(
    number: int, inject: Callable[[SimBoard], None], expected: set[FaultCode]
) -> None:
    bench = running(number)
    inject(bench.board)
    assert bench.until_fault() in expected
    assert bench.controller.state is State.FAULTED


def test_over_limit_current_is_caught_when_the_clamp_fails() -> None:
    bench = running(1)
    bench.board.clamp_override_a = 1.0
    bench.board.gain = 3.0
    assert bench.until_fault() is F.OVER_LIMIT


# -- faults present before arming ------------------------------------------


@pytest.mark.parametrize(
    ("number", "inject", "expected"),
    [
        pytest.param(1, set_flag("stuck_open"), F.RELAY_NOT_CLOSING, id="contacts-stuck-open"),
        pytest.param(1, set_flag("welded"), F.WELDED_CONTACT, id="welded"),
        pytest.param(1, set_flag("seal_in_broken"), F.RESTART_ON_RELEASE, id="no-seal-in"),
        pytest.param(1, set_flag("clamp_override_a", 1.0), F.TIER1_UNVERIFIED, id="no-clamp"),
        pytest.param(1, set_flag("never_done"), F.UNOBSERVED, id="scope-stuck"),
        pytest.param(1, set_flag("bank_v", 200.0), F.BANK_NOT_SAFE, id="bank-ignored-for-a"),
        pytest.param(8, set_flag("bank_scale", 0.5), F.BANK_ID_MISMATCH, id="bank-misfit"),
        pytest.param(8, set_flag("divider_open"), F.BANK_ID_MISMATCH, id="divider-open"),
        pytest.param(8, set_flag("bank_v", 200.0), F.BANK_NOT_SAFE, id="bank-charged"),
    ],
)
def test_preflight_fault(
    request: pytest.FixtureRequest,
    number: int,
    inject: Callable[[SimBoard], None],
    expected: FaultCode,
) -> None:
    bench = make_bench()
    inject(bench.board)
    if request.node.callspec.id == "bank-ignored-for-a":
        bench.arm(number)  # an A-only program does not depend on the B bank
        return
    assert arm_fault(bench, number) is expected


@pytest.mark.parametrize(
    ("action", "expected"),
    [
        (Action.PRESS_ARM, F.RELAY_NOT_CLOSING),
        (Action.PRESS_PANIC, F.PANIC_CHECK_FAILED),
        (Action.RELEASE_PANIC, F.PANIC_CHECK_FAILED),
    ],
)
def test_operator_check_not_performed(action: Action, expected: FaultCode) -> None:
    bench = make_bench()
    bench.operator.refuse.add(action)
    assert arm_fault(bench, 1) is expected


# -- watchdog and host stall -------------------------------------------------


def test_heartbeat_contract_while_running() -> None:
    bench = make_bench()
    bench.arm(1)
    beats: list[float] = []
    original = bench.controller.heartbeat.beat

    def spy() -> None:
        original()
        beats.append(bench.clock.now())

    bench.controller.heartbeat.beat = spy  # type: ignore[method-assign]
    bench.cycles(50)
    gaps = [b - a for a, b in zip(beats, beats[1:])]
    assert len(beats) == 50
    assert min(gaps) >= config.HEARTBEAT_INTERVAL_MIN_S - 1e-3
    assert max(gaps) <= config.HEARTBEAT_INTERVAL_MAX_S + 1e-3
    assert bench.board.contacts


def test_watchdog_times_out_when_beats_stop() -> None:
    bench = running(1)
    bench.clock.sleep(config.WATCHDOG_TIMEOUT_S - 0.07)
    assert bench.board.master
    bench.clock.sleep(0.2)
    assert not bench.board.master and not bench.board.contacts
    assert bench.until_fault() is F.HEARTBEAT_OVERRUN


def test_host_stall_opens_contacts_within_ceiling_and_never_resumes() -> None:
    bench = running(1)
    bench.board.release_s = config.RELAY_RELEASE_MAX_S
    stalled_at = bench.clock.now()
    beats = len(bench.board.edges)
    bench.clock.sleep(1.0)
    assert bench.board.contacts_opened_at[-1] - stalled_at <= config.HOST_STALL_CEILING_S
    assert len(bench.board.edges) == beats
    assert bench.until_fault() is F.HEARTBEAT_OVERRUN
    assert len(bench.board.edges) == beats, "no beat may follow a stall"


def test_stall_inside_a_cycle_writes_no_beat() -> None:
    bench = running(1)
    original = bench.controller.ad2.scope_read

    def slow(pair: str, window: float):  # type: ignore[no-untyped-def]
        record = original(pair, window)
        bench.clock.sleep(0.3)
        return record

    bench.controller.ad2.scope_read = slow  # type: ignore[method-assign]
    beats = len(bench.board.edges)
    assert bench.until_fault() is F.HEARTBEAT_OVERRUN
    assert len(bench.board.edges) == beats


# -- charge versus energy ----------------------------------------------------


def test_equal_charge_is_not_equal_energy() -> None:
    rate = 200e3
    narrow = integrate([0.08] * 20 + [-0.08] * 20, rate, 750)
    wide = integrate([0.04] * 40 + [-0.04] * 40, rate, 750)
    assert narrow.absolute_charge_c == pytest.approx(wide.absolute_charge_c)
    assert narrow.energy_j == pytest.approx(2 * wide.energy_j)


def test_same_bank_charge_at_double_voltage_trips_the_energy_limit() -> None:
    farad, volts = 6.5e-9, 700.0
    charge = farad * volts
    setpoint = 0.5 * charge * volts
    nominal = BDose(0.02, charge, charge, farad, setpoint, setpoint)
    check_b_dose(nominal, volts, farad, setpoint)
    doubled = BDose(0.04, charge, charge, farad / 2, setpoint, charge * volts)
    with pytest.raises(ControlFault) as caught:
        check_b_dose(doubled, 2 * volts, farad / 2, setpoint)
    assert caught.value.code is F.ENERGY_LIMIT


# -- USB loss ----------------------------------------------------------------


def test_usb_loss_with_armed_waveform_never_auto_resumes() -> None:
    bench = running(1)
    board = bench.board
    bench.clock.at(0.005, lambda: bench.dwf.disconnect(board))
    assert bench.until_fault() is F.DEVICE_LOST
    assert board.waves[0].started is not None, "the generator was left running"
    report = bench.controller.last_stop
    assert report and report.alarms and not board.contacts

    board.disconnected = False
    beats = len(board.edges)
    bench.controller.reconnect()
    assert bench.controller.state is State.SAFE
    assert all(wave.started is None for wave in board.waves)
    with pytest.raises(NotArmed):
        bench.controller.run_cycle()
    bench.clock.sleep(0.5)
    assert len(board.edges) == beats and not board.contacts
    bench.arm(1)
    bench.cycles(5)


def test_reconnect_while_still_unplugged_fails() -> None:
    bench = running(1)
    bench.dwf.disconnect(bench.board)
    assert bench.until_fault() is F.DEVICE_LOST
    with pytest.raises(ControlFault):
        bench.controller.reconnect()
    assert bench.controller.state is State.DISCONNECTED


# -- S4 evidence -------------------------------------------------------------


@pytest.mark.parametrize("fault", ["divider_open", "welded"])
def test_stop_evidence_flags_unproven_bank_state(fault: str) -> None:
    bench = charged_b()
    setattr(bench.board, fault, True)
    report = bench.controller.stop()
    assert any("bank" in alarm for alarm in report.alarms), report
    assert set(report.requests.values()) == {"sent"}


def test_stop_sends_every_request_even_when_one_fails() -> None:
    bench = running(1)

    def broken() -> None:
        raise ControlFault(F.DEVICE_LOST, "injected")

    bench.controller.ad2.awg_stop = broken  # type: ignore[method-assign]
    report = bench.controller.stop()
    assert report.requests["stop generators"].startswith("failed")
    for name in ("B trigger low", "pump off", "relay inhibit"):
        assert report.requests[name] == "sent"
    assert report.alarms
    assert bench.board.net(config.DIO_RELAY_INHIBIT) == config.RELAY_INHIBIT_ASSERTED


def test_interrupt_during_a_stop_request_still_sends_the_rest() -> None:
    bench = running(1)

    def interrupt() -> None:
        raise KeyboardInterrupt

    bench.controller.ad2.awg_stop = interrupt  # type: ignore[method-assign]
    with pytest.raises(KeyboardInterrupt):
        bench.controller.stop()
    report = bench.controller.last_stop
    assert report and report.requests["relay inhibit"] == "sent"
    assert bench.controller.state is State.STOPPED


def test_interrupt_runs_the_stop_sequence() -> None:
    bench = running(1)

    def interrupt(pair: str, window: float) -> None:
        raise KeyboardInterrupt

    bench.controller.ad2.scope_read = interrupt  # type: ignore[assignment,method-assign]
    with pytest.raises(KeyboardInterrupt):
        bench.controller.run_cycle()
    bench.assert_safe()


# -- every DIO line stuck low and stuck high ---------------------------------

OUTPUTS = {
    "heartbeat": config.DIO_HEARTBEAT,
    "inhibit": config.DIO_RELAY_INHIBIT,
    "sck": config.DIO_POT_SCK,
    "si": config.DIO_POT_SI,
    "cs-a1": config.DIO_POT_CS_A1,
    "cs-a2": config.DIO_POT_CS_A2,
    "pump": config.DIO_PUMP,
    "trigger": config.DIO_B_TRIGGER,
    "mux0": config.DIO_MUX_S0,
    "mux1": config.DIO_MUX_S1,
}
B_LINES = {"pump", "trigger"}
_SPI = {F.DIO_READBACK, F.TIER1_UNVERIFIED}
_MUX = {F.DIO_READBACK, F.MUX_SIGNATURE}
EXPECTED = {
    "heartbeat": {F.DIO_READBACK, F.RELAY_NOT_CLOSING},
    "inhibit": {F.DIO_READBACK, F.RELAY_NOT_CLOSING, F.WELDED_CONTACT},
    "sck": _SPI,
    "si": _SPI,
    "cs-a1": _SPI,
    "cs-a2": _SPI,
    "pump": {F.BANK_ID_MISMATCH, F.BANK_NOT_SAFE},
    "trigger": {F.DIO_READBACK, F.UNOBSERVED},
    "mux0": _MUX,
    "mux1": _MUX,
}


def detected(bench: Bench, number: int) -> FaultCode | None:
    """Arm and run; the fault that ended it, or None if the run survived."""
    try:
        bench.arm(number)
        for _ in range(80):
            bench.controller.run_cycle()
    except ControlFault as fault:
        assert bench.controller.state is State.FAULTED
        return fault.code
    return None


@pytest.mark.parametrize("where", ["pin_stuck", "board_stuck"])
@pytest.mark.parametrize("level", [0, 1])
@pytest.mark.parametrize("name", sorted(OUTPUTS))
def test_stuck_output_line_is_detected(name: str, level: int, where: str) -> None:
    bench = make_bench()
    getattr(bench.board, where)[OUTPUTS[name]] = level
    bench.board.update()
    assert detected(bench, 8 if name in B_LINES else 1) in EXPECTED[name]
    assert len(bench.board.strikes) <= 1


@pytest.mark.parametrize(
    ("line", "level"),
    [
        (config.DIO_PANIC_SENSE, 0),
        (config.DIO_PANIC_SENSE, 1),
        (config.DIO_LATCH_STATUS, 1 - config.LATCH_STATUS_OK),
    ],
)
def test_stuck_input_line_is_detected(line: int, level: int) -> None:
    bench = make_bench()
    bench.board.pin_stuck[line] = level
    expected = {F.SCR_LATCH} if line == config.DIO_LATCH_STATUS else {F.PANIC, F.PANIC_CHECK_FAILED}
    assert detected(bench, 1) in expected


def test_latch_sense_stuck_ok_still_faults_on_missing_output() -> None:
    bench = running(1)
    bench.board.pin_stuck[config.DIO_LATCH_STATUS] = config.LATCH_STATUS_OK
    bench.board.latch = True
    assert bench.until_fault() is F.UNOBSERVED


@pytest.mark.parametrize("level", [0, 1])
@pytest.mark.parametrize("name", sorted(set(OUTPUTS) - B_LINES - {"cs-a1", "cs-a2", "sck", "si"}))
def test_line_sticking_mid_run_never_passes_silently(name: str, level: int) -> None:
    bench = running(1)
    bench.board.pin_stuck[OUTPUTS[name]] = level
    try:
        for _ in range(60):
            bench.controller.run_cycle()
    except ControlFault:
        return
    assert bench.controller.stop().alarms, "stuck line was not noticed"


# -- fire only when observable, and per-pulse dosimetry ----------------------


def test_no_burst_starts_when_the_mux_cannot_be_selected() -> None:
    bench = running(1)
    started: list[object] = []
    bench.controller.ad2.awg_start = started.append  # type: ignore[method-assign,assignment]
    bench.board.pin_stuck[config.DIO_MUX_S0] = 1
    assert bench.until_fault() is F.DIO_READBACK
    assert not started


def test_per_pulse_charge_is_current_times_width() -> None:
    bench = running(6)
    assert bench.controller.totals.a_peak_phase_charge_c == pytest.approx(0.020 * 50e-6, rel=0.1)


def test_auto_off_ends_the_program() -> None:
    bench = running(10)
    bench.controller._start_s -= 15 * 60
    assert bench.controller.run_cycle() is False
    assert bench.controller.state is State.STOPPED
    bench.assert_safe()
