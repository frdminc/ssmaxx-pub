"""The section 5 sequences: S1 power-up, S2 program start, S3 run, S4 stop.

Rules that hold everywhere: the heartbeat is written only at the end of a cycle
whose checks all passed; every fault ends in S4; S4 writes run unconditionally
and evidence is judged afterwards; nothing resumes by itself.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol

from . import config
from .device import Ad2, Clock, RealClock, ScopeRecord
from .dio import DigitalLines, Heartbeat, tier1_code, tier1_threshold
from .envelope import storage_voltage, validate_b_settings, validate_program
from .faults import ArmRefused, ControlFault, FaultCode, NotArmed
from .observe import (
    BDose,
    RecordValidator,
    a_current,
    b_current,
    b_dose,
    b_onset,
    bank_volts,
    check_b_dose,
    check_b_idle,
    compare_events,
    mean,
    smooth,
)
from .programs import PROGRAMS, Program
from .pump import PumpRegulator
from .scheduler import (
    AScheduler,
    ASettings,
    BScheduler,
    BSettings,
    check_a_settings,
    default_a_settings,
    default_b_settings,
)
from .waveforms import ChannelPlan, Shape, render_frame


class State(Enum):
    DISCONNECTED = "disconnected"
    SAFE = "safe"
    ARMED = "armed"
    RUNNING = "running"
    STOPPED = "stopped"
    FAULTED = "faulted"


class Action(Enum):
    """Things only a person at the bench can do."""

    PRESS_ARM = "press the arm button"
    PRESS_PANIC = "press and hold the panic button"
    RELEASE_PANIC = "release the panic button"


class OperatorPanel(Protocol):
    def instruct(self, action: Action) -> None:
        """Show an instruction; must return immediately."""
        ...


@dataclass
class StopReport:
    """S4 outcome: what was asked, what was seen, and what looks wrong."""

    reason: str
    requests: dict[str, str] = field(default_factory=dict)
    evidence: dict[str, str] = field(default_factory=dict)
    alarms: list[str] = field(default_factory=list)


@dataclass
class Totals:
    """Running dosimetry of the current session."""

    a_phases: int = 0
    a_charge_c: float = 0.0
    a_peak_phase_charge_c: float = 0.0
    a_energy_j: float = 0.0
    b_pulses: int = 0
    b_charge_c: float = 0.0
    b_energy_j: float = 0.0


class Controller:
    """Owns the AD2 and runs one program at a time."""

    def __init__(
        self,
        dwf: Any,
        operator: OperatorPanel,
        load_ohm: float = config.DEFAULT_LOAD_OHM,
        clock: Clock | None = None,
    ) -> None:
        self.clock: Clock = clock or RealClock()
        self.operator = operator
        self.load_ohm = load_ohm
        self.ad2 = Ad2(dwf, self.clock)
        self.lines = DigitalLines(self.ad2)
        self.heartbeat = Heartbeat(self.lines, self.clock)
        self.validator = RecordValidator()
        self.state = State.DISCONNECTED
        self.fault: ControlFault | None = None
        self.last_stop: StopReport | None = None
        self.totals = Totals()
        self.last_b_dose: BDose | None = None
        self.program: Program | None = None
        self.a_scheduler: AScheduler | None = None
        self.b_scheduler: BScheduler | None = None
        self._pump: PumpRegulator | None = None
        self._bank: tuple[float, float] | None = None  # (volts, time) last seen
        self._start_s = 0.0
        self._charge_since_s = 0.0
        self._cycles = 0

    # -- S1 ----------------------------------------------------------------

    def power_up(self) -> None:
        """Open the device and drive everything to the safe state."""
        self.state = State.DISCONNECTED
        self.heartbeat.reset()
        self.validator.reset()
        self.program = self.a_scheduler = self.b_scheduler = None
        self._pump = self._bank = self.fault = None
        self.ad2.open()
        self.ad2.awg_stop()
        self.lines.initialise_safe()
        self.ad2.pump_pwm(0.0)
        self.lines.verify()
        self.state = State.SAFE

    def reconnect(self) -> None:
        """After a USB loss: back to SAFE only; a program must be armed again."""
        self.ad2.close()
        self.power_up()

    # -- acquisition helpers ------------------------------------------------

    def _idle_capture(
        self, pair: str, window_s: float = config.B_PREREAD_WINDOW_S, validate: bool = True
    ) -> ScopeRecord:
        """Capture with nothing commanded."""
        self.lines.select_mux(pair)
        self.ad2.scope_arm(window_s)
        self.ad2.scope_trigger()
        record = self.ad2.scope_read(pair, window_s)
        if validate:
            empty = pair == "B" and abs(bank_volts(record)) < config.B_BANK_SAFE_V
            self.validator.check(record, bank_empty=empty)
        return record

    def _check_quiet_a(self, record: ScopeRecord) -> None:
        for channel in config.AWG_CHANNELS:
            compare_events(record, channel, (), 0.0, config.A_TIER2_TRIP_A, self.load_ohm)

    def _play_a(self, plans: Sequence[ChannelPlan]) -> ScopeRecord:
        """Play a finite burst and capture it (an empty plan captures silence)."""
        window = config.BURST_WINDOW_S
        self.lines.select_mux("A")
        self.ad2.awg_stop()
        for plan in plans:
            self.ad2.awg_load(plan)
        trigger = plans[0].channel if plans else None
        self.ad2.scope_arm(window, trigger)
        if plans:
            self.ad2.awg_start([plan.channel for plan in plans])
        else:
            self.ad2.scope_trigger()
        record = self.ad2.scope_read("A", window)
        self.ad2.awg_stop()
        self.validator.check(record)
        return record

    # -- S2 ----------------------------------------------------------------

    def start_program(
        self,
        number: int,
        a_settings: ASettings | None = None,
        b_settings: BSettings | None = None,
    ) -> None:
        """Validate, verify the hardware chain and arm.  Raises on any doubt."""
        if self.state is not State.SAFE:
            raise NotArmed(f"programs start from SAFE, not {self.state.value}")
        program = PROGRAMS[number]
        validate_program(program, self.load_ohm)
        if program.mixed:
            raise ArmRefused(
                "program needs the A relays opened around each B strike; "
                "the single relay-inhibit line cannot do that"
            )
        a_run = b_run = None
        if program.a:
            a_run = a_settings or default_a_settings(program.a)
            check_a_settings(program.a, a_run, self.load_ohm)
        if program.b:
            b_run = b_settings or default_b_settings(program.b[0])
            if b_run.variant not in program.b:
                raise ArmRefused("B variant does not belong to this program")
            validate_b_settings(b_run.variant, b_run.rate_hz, b_run.energy_j)
        self.totals = Totals()
        try:
            self.lines.verify()
            self.lines.check_interlocks()
            self._check_quiet_a(self._idle_capture("A"))
            record = self._idle_capture("B", validate=False)
            self.validator.check(record)
            if b_run:
                if abs(bank_volts(record)) >= config.B_BANK_SAFE_V:
                    raise ControlFault(FaultCode.BANK_NOT_SAFE, f"{bank_volts(record):.0f} V")
                check_b_idle(record)
                self._identify_bank(b_run.variant.bank_f)
            if a_run:
                self._demagnetise()
            self._verify_relay_chain()
            if a_run:
                self._verify_tier1(a_run.current_a)
        except ControlFault as fault:
            self._abort(fault)
            raise
        except BaseException:
            self.stop("interrupted during program start")
            raise
        self.program = program
        if program.a and a_run:
            self.a_scheduler = AScheduler(program.a, a_run)
        if b_run:
            self.b_scheduler = BScheduler(b_run)
            self._pump = PumpRegulator(storage_voltage(b_run.energy_j, b_run.variant.bank_f))
        self._cycles = 0
        self.state = State.ARMED

    def _identify_bank(self, bank_f: float) -> None:
        """Charge from empty and compare the time constant with the selector."""
        window = config.B_BANK_ID_CAPTURE_S
        self.lines.select_mux("B")
        self.ad2.scope_arm(window)
        self.ad2.scope_trigger()
        self.ad2.pump_pwm(config.B_BANK_ID_TARGET_V / config.B_RAIL_MAX_V)
        try:
            record = self.ad2.scope_read("B", window)
        finally:
            self.ad2.pump_pwm(0.0)
        self.validator.check(record)
        base = config.MUX_BASELINE_B_V[0]
        volts = smooth(
            [(v - base) * config.B_DIVIDER_RATIO for v in record.ch1], config.DETECT_SMOOTH_SAMPLES
        )
        final = mean(volts[-len(volts) // 10 :])
        if final < config.B_CHARGE_PROGRESS_FRACTION * config.B_BANK_ID_TARGET_V:
            raise ControlFault(FaultCode.BANK_ID_MISMATCH, f"bank reached only {final:.0f} V")
        if final > config.B_OVERVOLTAGE_TRIP_V:
            raise ControlFault(FaultCode.BANK_OVERVOLTAGE, f"{final:.0f} V")
        start = record.pretrigger
        t10, t63 = (
            next(i for i in range(start, len(volts)) if volts[i] >= part * final)
            for part in (0.10, 1 - math.exp(-1))
        )
        tau = (t63 - t10) / record.rate_hz / (1 + math.log(0.9))
        expected = config.B_CHARGE_CHAIN_OHM * bank_f
        if abs(tau - expected) > config.B_BANK_ID_TOLERANCE * expected:
            raise ControlFault(
                FaultCode.BANK_ID_MISMATCH, f"tau {tau * 1e3:.2f} ms, expected {expected * 1e3:.2f}"
            )
        deadline = self.clock.now() + config.BANK_DRAIN_TIMEOUT_S
        while abs(bank_volts(self._idle_capture("B"))) >= config.B_BANK_SAFE_V:
            if self.clock.now() > deadline:
                raise ControlFault(FaultCode.BANK_NOT_SAFE, "bank did not drain")
            self.clock.sleep(config.CYCLE_TARGET_S)

    def _demagnetise(self) -> None:
        """Decaying 50 Hz drive with the relays inhibited."""
        self.lines.relays_allow(False)
        count = config.AWG_BUFFER_SAMPLES
        cycles = config.DEMAG_FREQUENCY_HZ * config.DEMAG_DURATION_S
        raw = [(1 - i / count) * math.sin(2 * math.pi * cycles * i / count) for i in range(count)]
        offset = mean(raw)
        peak = max(abs(v - offset) for v in raw)
        samples = tuple((v - offset) / peak for v in raw)
        for channel in config.AWG_CHANNELS:
            self.ad2.awg_load(
                ChannelPlan(
                    channel, samples, config.DEMAG_DURATION_S, 0.0, 1, config.PROBE_CURRENT_A, ()
                )
            )
        self.ad2.awg_start(config.AWG_CHANNELS)
        self.clock.sleep(config.DEMAG_DURATION_S + config.CYCLE_MARGIN_S)
        self.ad2.awg_stop()

    def _beat_cycles(self, count: int = config.ARM_SETTLE_CYCLES) -> None:
        for _ in range(count):
            self.heartbeat.check_not_stalled()
            self.lines.check_interlocks(allow_panic=True)
            self.lines.verify()
            self.heartbeat.beat()

    def _probe_plans(self, current_a: float) -> tuple[ChannelPlan, ...]:
        period = 1.0 / config.PROBE_RATE_HZ
        frame = 2 * config.PROBE_WIDTH_S * config.FRAME_MARGIN
        samples, phases = render_frame(Shape.BIPHASIC, config.PROBE_WIDTH_S, 0.0, frame)
        repeat = int(config.BURST_WINDOW_S / period + 1e-9)
        return tuple(
            ChannelPlan(channel, samples, frame, period - frame, repeat, current_a, phases)
            for channel in config.AWG_CHANNELS
        )

    def _probe(self) -> tuple[bool, bool]:
        """One beating probe cycle: ``(any current, every expected phase seen)``.

        A record caught while a relay is still closing is "any" but not
        "complete": it never counts as closed, and never as absent.
        """
        self.heartbeat.check_not_stalled()
        self.lines.check_interlocks(allow_panic=True)
        current = config.PROBE_CURRENT_A
        plans = self._probe_plans(current)
        record = self._play_a(plans)
        flows = any(
            abs(i) >= config.A_DETECTION_FLOOR_A
            for ch in config.AWG_CHANNELS
            for i in smooth(a_current(record, ch), config.DETECT_SMOOTH_SAMPLES)
        )
        complete = flows
        if flows:
            try:
                for plan in plans:
                    compare_events(
                        record, plan.channel, plan.expected_phases(), current,
                        config.A_TIER2_TRIP_A, self.load_ohm,
                    )
            except ControlFault as fault:
                if fault.code is not FaultCode.UNOBSERVED:
                    raise
                complete = False
        self.lines.verify()
        self.heartbeat.beat()
        return flows, complete

    def _flows(self) -> bool:
        return self._probe()[0]

    def _closes(self) -> bool:
        return self._probe()[1]

    def _wait_for(self, condition: Callable[[], bool], code: FaultCode, detail: str) -> None:
        deadline = self.clock.now() + config.OPERATOR_TIMEOUT_S
        while not condition():
            if self.clock.now() > deadline:
                raise ControlFault(code, detail)

    def _panic_reads(self, pressed: bool) -> Callable[[], bool]:
        def condition() -> bool:
            self._beat_cycles(1)
            return self.lines.check_interlocks(allow_panic=True) is pressed

        return condition

    def _verify_relay_chain(self) -> None:
        """Relays close, open on inhibit, drop on panic and stay dropped."""
        no_close = (FaultCode.RELAY_NOT_CLOSING, "no output current with relays enabled")
        self.lines.relays_allow(True)
        self._beat_cycles()
        self.operator.instruct(Action.PRESS_ARM)
        self._wait_for(self._closes, *no_close)
        self.lines.relays_allow(False)
        self._beat_cycles()
        if self._flows():
            raise ControlFault(FaultCode.WELDED_CONTACT, "current flows with relays inhibited")
        self.lines.relays_allow(True)
        self._beat_cycles()
        self._wait_for(self._closes, *no_close)
        self.operator.instruct(Action.PRESS_PANIC)
        failed = FaultCode.PANIC_CHECK_FAILED
        self._wait_for(self._panic_reads(True), failed, "panic sense never read pressed")
        self._beat_cycles()
        if self._flows():
            raise ControlFault(failed, "current flows with panic pressed")
        self.operator.instruct(Action.RELEASE_PANIC)
        self._wait_for(self._panic_reads(False), failed, "panic sense never released")
        self._beat_cycles()
        if self._flows():
            raise ControlFault(FaultCode.RESTART_ON_RELEASE, "output returned without re-arming")
        self.operator.instruct(Action.PRESS_ARM)
        self._wait_for(self._closes, *no_close)
        self.lines.check_interlocks()

    def _set_tier1(self, threshold_a: float) -> None:
        self.heartbeat.check_not_stalled()
        code = tier1_code(threshold_a)
        for line in (config.DIO_POT_CS_A1, config.DIO_POT_CS_A2):
            self.lines.write_digipot(line, code)
        self.heartbeat.beat()

    def _levels(self, current_a: float) -> list[float]:
        """Mean sign-corrected phase level per channel during a probe."""
        self.heartbeat.check_not_stalled()
        plans = self._probe_plans(current_a)
        record = self._play_a(plans)
        levels = []
        for plan in plans:
            current = a_current(record, plan.channel)
            seen = []
            for phase in plan.expected_phases():
                first = record.pretrigger + int((phase.start_s + config.DETECT_ALIGN_GUARD_S) * record.rate_hz)
                last = record.pretrigger + int(
                    (phase.start_s + phase.duration_s - config.DETECT_ALIGN_GUARD_S) * record.rate_hz
                )
                seen.append(mean(current[first:last]) * math.copysign(1, phase.amplitude))
            levels.append(mean(seen))
        self.heartbeat.beat()
        return levels

    def _verify_tier1(self, setpoint_a: float) -> None:
        """Program a low threshold and prove that it clamps, then set the real one."""
        self._set_tier1(config.TIER1_TEST_THRESHOLD_A)
        for drive, expected in (
            (config.TIER1_TEST_BELOW_A, config.TIER1_TEST_BELOW_A),
            (config.TIER1_TEST_ABOVE_A, config.TIER1_TEST_THRESHOLD_A),
        ):
            for channel, level in enumerate(self._levels(drive)):
                if abs(level - expected) > config.TIER1_TEST_TOLERANCE * expected:
                    raise ControlFault(
                        FaultCode.TIER1_UNVERIFIED,
                        f"A{channel + 1}: {drive * 1e3:.0f} mA drive read {level * 1e3:.1f} mA",
                    )
        threshold = tier1_threshold(setpoint_a)
        self._set_tier1(threshold)
        drive = min(config.PROBE_CURRENT_A, threshold * 0.75)
        for channel, level in enumerate(self._levels(drive)):
            if abs(level - drive) > config.TIER1_TEST_TOLERANCE * drive:
                raise ControlFault(FaultCode.TIER1_UNVERIFIED, f"A{channel + 1} after final write")

    # -- S3 ----------------------------------------------------------------

    @property
    def elapsed_s(self) -> float:
        return self.clock.now() - self._start_s

    def run_cycle(self) -> bool:
        """One control cycle.  Returns False when the program ended itself."""
        if self.state is State.ARMED:
            self._start_s = self._charge_since_s = self.clock.now()
            self.state = State.RUNNING
        elif self.state is not State.RUNNING:
            raise NotArmed(f"no armed program (state {self.state.value})")
        began = self.clock.now()
        try:
            self.heartbeat.check_not_stalled()
            self.lines.check_interlocks()
            self.lines.verify()
            sched = self.a_scheduler
            if sched and sched.settings.auto_off_s and self.elapsed_s >= sched.settings.auto_off_s:
                self.stop("auto-off")
                return False
            period = config.CYCLE_TARGET_S
            if sched:
                self._a_cycle(sched)
            if self.b_scheduler:
                self._b_cycle(self.b_scheduler)
                period = min(
                    max(1 / self.b_scheduler.settings.rate_hz, config.HEARTBEAT_INTERVAL_MIN_S),
                    period,
                )
            self._cycles += 1
            if self._cycles % config.MUX_SIGNATURE_PERIOD_CYCLES == 0:
                self._check_other_pair()
            self.lines.check_interlocks()
            self.lines.verify()
            self.clock.sleep(began + period - self.clock.now() - config.CYCLE_MARGIN_S)
            self.heartbeat.beat()
        except ControlFault as fault:
            self._abort(fault)
            raise
        except BaseException:
            self.stop("interrupted")
            raise
        return True

    def run(self, seconds: float) -> StopReport:
        """Run the armed program for ``seconds`` and stop."""
        end = self.clock.now() + seconds
        while self.clock.now() < end and self.run_cycle():
            pass
        if self.state is State.RUNNING or self.state is State.ARMED:
            return self.stop("duration complete")
        assert self.last_stop is not None
        return self.last_stop

    def _a_cycle(self, sched: AScheduler) -> None:
        plans = sched.next_burst(self.elapsed_s)
        record = self._play_a(plans)
        by_channel = {plan.channel: plan for plan in plans}
        limit = tier1_threshold(sched.settings.current_a)
        for channel in config.AWG_CHANNELS:
            plan = by_channel.get(channel)
            result = compare_events(
                record,
                channel,
                plan.expected_phases() if plan else (),
                plan.amplitude_a if plan else 0.0,
                limit,
                self.load_ohm,
            )
            self.totals.a_phases += result.observed_phases
            self.totals.a_charge_c += result.dose.absolute_charge_c
            self.totals.a_energy_j += result.dose.energy_j
            self.totals.a_peak_phase_charge_c = max(
                self.totals.a_peak_phase_charge_c, *map(abs, result.phase_charge_c), 0.0
            )

    def _b_cycle(self, sched: BScheduler) -> None:
        pump = self._pump
        assert pump is not None
        record = self._idle_capture("B")
        volts = bank_volts(record)
        ceiling = min(
            config.B_OVERVOLTAGE_TRIP_V, pump.setpoint_v * (1 + config.B_PREFIRE_TOLERANCE)
        )
        if volts > ceiling:
            raise ControlFault(FaultCode.BANK_OVERVOLTAGE, f"{volts:.0f} V above {ceiling:.0f}")
        check_b_idle(record)
        self._bank = (volts, self.clock.now())
        charged = volts >= config.B_CHARGE_PROGRESS_FRACTION * pump.setpoint_v
        if not charged and self.clock.now() - self._charge_since_s > config.B_CHARGE_TIMEOUT_S:
            raise ControlFault(FaultCode.BANK_CHARGE_TIMEOUT, f"bank reads {volts:.0f} V")
        self.ad2.pump_pwm(pump.update(volts))
        ready = abs(volts - pump.setpoint_v) <= config.B_PREFIRE_TOLERANCE * pump.setpoint_v
        if ready and sched.due(self.elapsed_s):
            self._fire_b(sched, pump)

    def _fire_b(self, sched: BScheduler, pump: PumpRegulator) -> None:
        """Pump off, one capped gate pulse, observe it, account for it."""
        window = config.B_FIRE_WINDOW_S
        self.ad2.pump_pwm(0.0)
        self.clock.sleep(config.B_PUMP_OFF_LEAD_S)
        self.ad2.scope_arm(window)
        self.ad2.scope_trigger()
        began = self.clock.now()
        try:
            self.lines.write(config.DIO_B_TRIGGER, 1)
            self.clock.sleep(config.B_GATE_ON_S)
        finally:
            self.lines.write(config.DIO_B_TRIGGER, 0)
        held = self.clock.now() - began
        if held > config.B_GATE_CAP_S:
            raise ControlFault(FaultCode.OVER_LIMIT, f"gate held {held * 1e3:.2f} ms")
        self.lines.verify()
        record = self.ad2.scope_read("B", window)
        self.validator.check(record)
        onset = b_onset(record)
        volts = bank_volts(record)
        bank = sched.settings.variant.bank_f
        dose = b_dose(b_current(record), record.rate_hz, onset, volts, bank)
        self.last_b_dose = dose
        self.totals.b_pulses += 1
        self.totals.b_charge_c += dose.bank_charge_c
        self.totals.b_energy_j += dose.delivered_energy_j
        check_b_dose(dose, volts, bank, sched.settings.energy_j)
        self._bank = (0.0, self.clock.now())
        sched.fired(self.elapsed_s)
        self._charge_since_s = self.clock.now()
        self.ad2.pump_pwm(pump.duty)

    def _check_other_pair(self) -> None:
        """Periodic proof that the multiplexer still switches."""
        if self.b_scheduler:
            self._check_quiet_a(self._idle_capture("A"))
        else:
            self._idle_capture("B")

    # -- S4 ----------------------------------------------------------------

    def _abort(self, fault: ControlFault) -> None:
        self.fault = fault
        self.stop(str(fault))
        self.state = State.FAULTED

    def stop(self, reason: str = "operator stop") -> StopReport:
        """Request the safe state, then gather evidence.

        A failed request or check never raises.  An interrupt arriving during a
        request is re-raised only after every request has been attempted.
        """
        report = StopReport(reason)
        self.heartbeat.reset()  # and no further beats: the watchdog drops out
        requests: tuple[tuple[str, Callable[[], None]], ...] = (
            ("stop generators", self.ad2.awg_stop),
            ("B trigger low", lambda: self.lines.write(config.DIO_B_TRIGGER, 0)),
            ("pump off", lambda: self.ad2.pump_pwm(0.0)),
            ("relay inhibit", lambda: self.lines.relays_allow(False)),
        )
        interrupt: BaseException | None = None
        for name, request in requests:
            try:
                request()
                report.requests[name] = "sent"
            except BaseException as error:  # every later request must still run
                report.requests[name] = f"failed: {error!r}"
                report.alarms.append(f"{name} not sent: {error!r}")
                if not isinstance(error, Exception):
                    interrupt = error
        self.program = self.a_scheduler = self.b_scheduler = None
        self._pump = None
        if self.state is not State.DISCONNECTED:
            self.state = State.STOPPED
        self.last_stop = report
        if interrupt is not None:
            raise interrupt
        self.clock.sleep(config.RELAY_RELEASE_MAX_S)
        checks: tuple[tuple[str, Callable[[], str]], ...] = (
            ("digital readback", self._evidence_dio),
            ("generators", self._evidence_awg),
            ("output record", self._evidence_quiet),
            ("bank decay", self._evidence_bank),
        )
        for name, check in checks:
            try:
                report.evidence[name] = check()
            except Exception as error:  # evidence is post-hoc: record and carry on
                report.alarms.append(f"{name}: {error}")
        return report

    def _evidence_dio(self) -> str:
        self.lines.verify()
        return "outputs read back safe"

    def _evidence_awg(self) -> str:
        if self.ad2.awg_running():
            raise ControlFault(FaultCode.UNEXPECTED_EVENT, "a generator still reports running")
        return "idle"

    def _evidence_quiet(self) -> str:
        self._check_quiet_a(self._idle_capture("A", validate=False))
        return "no current seen (this does not prove the contacts opened)"

    def _evidence_bank(self) -> str:
        """The bank must fall at the open-contact (bleed) rate."""
        first = self._idle_capture("B", validate=False)
        at_first = self.clock.now()
        self.clock.sleep(config.B_DECAY_OBSERVE_S)
        second = self._idle_capture("B", validate=False)
        span = self.clock.now() - at_first
        for record in (first, second):
            if len(record.ch1) != record.requested or max(record.ch1) == min(record.ch1):
                raise ControlFault(FaultCode.UNOBSERVED, "bank channel unreadable")
        v0, v1 = bank_volts(first), bank_volts(second)
        slow = 1 + config.B_DECAY_FIT_TOLERANCE
        if self._bank:
            volts, seen_at = self._bank
            fastest = config.B_DECAY_TAU_BLEED_S * (1 - config.B_DECAY_FIT_TOLERANCE)
            lowest = volts * math.exp(-(at_first - seen_at) / fastest)
            if v0 < lowest - config.B_BANK_SAFE_V:
                raise ControlFault(
                    FaultCode.BANK_NOT_SAFE,
                    f"bank fell implausibly fast ({volts:.0f} V to {v0:.0f} V)",
                )
        limit = v0 * math.exp(-span / (config.B_DECAY_TAU_BLEED_S * slow)) + config.B_BANK_SAFE_V
        if v1 > limit or v1 < -config.B_BANK_SAFE_V:
            raise ControlFault(
                FaultCode.BANK_NOT_SAFE, f"bank {v0:.0f} V then {v1:.0f} V: not bleeding down"
            )
        return f"bank {v0:.0f} V then {v1:.0f} V"
