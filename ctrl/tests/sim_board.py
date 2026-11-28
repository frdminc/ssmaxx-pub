"""Simulated LV emulator board, virtual clock and operator.

The model is deliberately behavioural: just enough of the watchdog, seal-in
master, output contacts, Tier-1 clamp, multiplexer, generator, scope and bank
for the controller's checks to have something real to disagree with.
"""

from __future__ import annotations

import math
import random
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass

from emulator import config
from emulator.controller import Action
from emulator.dio import SAFE_LEVELS

STEP_S = 100e-6
OPERATE_S = 0.005
ONE_SHOT_S = 0.002
HISTORY_S = 0.12
NOISE_A_V = 0.004
NOISE_B_V = 0.001
LOAD_OHM = config.DEFAULT_LOAD_OHM


class SimClock:
    """Virtual time; sleeping advances the board in small steps."""

    def __init__(self) -> None:
        self.t = 0.0
        self.board: SimBoard | None = None
        self.events: list[tuple[float, Callable[[], None]]] = []

    def now(self) -> float:
        return self.t

    def at(self, delay_s: float, action: Callable[[], None]) -> None:
        self.events.append((self.t + delay_s, action))

    def sleep(self, seconds: float) -> None:
        end = self.t + max(seconds, 0.0)
        while self.t < end - 1e-12:
            self.t = min(self.t + STEP_S, end)
            due = [e for e in self.events if e[0] <= self.t]
            for event in due:
                self.events.remove(event)
                event[1]()
            if self.board:
                self.board.update()


@dataclass
class Wave:
    """What one generator channel is set up to play."""

    samples: tuple[float, ...] = ()
    amplitude: float = 0.0
    run: float = 0.0
    wait: float = 0.0
    repeat: int = 1
    master: int | None = None
    started: float | None = None

    def volts(self, t: float) -> float:
        if self.started is None or not self.samples:
            return 0.0
        period = self.wait + self.run
        index, offset = divmod(t - self.started, period)
        if t < self.started or index >= self.repeat or offset < self.wait:
            return 0.0
        position = int((offset - self.wait) / self.run * len(self.samples))
        return self.amplitude * self.samples[min(position, len(self.samples) - 1)]

    def busy(self, t: float) -> bool:
        return self.started is not None and t < self.started + self.repeat * (self.wait + self.run)


@dataclass
class Strike:
    start: float
    end: float
    volts: float
    ohm: float
    farad: float

    def current(self, t: float) -> float:
        if not self.start <= t < self.end:
            return 0.0
        pulse = self.volts / self.ohm * math.exp(-(t - self.start) / (self.ohm * self.farad))
        return pulse + self.volts / (config.B_CHARGE_CHAIN_OHM + self.ohm)


class SimBoard:
    """Board state plus the switches the tests use to break it."""

    def __init__(self, clock: SimClock, seed: int = 1) -> None:
        self.clock = clock
        clock.board = self
        self.random = random.Random(seed)
        # Host-side registers.
        self.dio_value = 0
        self.dio_enable = 0
        self.pwm_duty = 0.0
        self.waves = [Wave(), Wave()]
        # Board state.
        self.bank_v = 0.0
        self.bank_f = config.B_BANK_MAX_F
        self.master = False
        self.contacts = False
        self._contact_target = False
        self._contact_due = 0.0
        self._last_edge: float | None = None
        self._last_hb = 0
        self._last_trigger = 0
        self._sck = 0
        self._shift: dict[int, tuple[int, int]] = {}  # chip select -> (word, clocks)
        self.pot_codes = {config.DIO_POT_CS_A1: 128, config.DIO_POT_CS_A2: 128}
        self.strikes: list[Strike] = []
        self.history: deque[tuple[float, float, bool]] = deque()
        self._last_t = 0.0
        # Observability for assertions.
        self.edges: list[float] = []
        self.contacts_opened_at: list[float] = []
        self.gate_widths: list[float] = []
        self._gate_rise = 0.0
        # Fault switches.
        self.pin_stuck: dict[int, int] = {}  # readback sees it
        self.board_stuck: dict[int, int] = {}  # readback is blind to it
        self.welded = False
        self.stuck_open = False
        self.release_s = config.RELAY_RELEASE_TYPICAL_S
        self.panic = False
        self.latch = False
        self.seal_in_broken = False  # master re-closes by itself
        self.clamp_override_a: float | None = None
        self.bank_scale = 1.0
        self.divider_open = False
        self.dead_supply = False
        self.b_switch_stuck = False
        self.bank_runaway = False
        self.mux_stuck: int | None = None
        self.freeze = False
        self.empty = False
        self.flat = False
        self.clip = False
        self.never_done = False
        self.awg_never_starts = False
        self.dead_output: int | None = None
        self.gain = 1.0
        self.disconnected = False

    # -- lines -------------------------------------------------------------

    def pin(self, line: int) -> int:
        """Level the AD2 would read back."""
        if line in self.pin_stuck:
            return self.pin_stuck[line]
        if line == config.DIO_PANIC_SENSE:
            return 1 - config.PANIC_SENSE_OK if self.panic else config.PANIC_SENSE_OK
        if line == config.DIO_LATCH_STATUS:
            return 1 - config.LATCH_STATUS_OK if self.latch else config.LATCH_STATUS_OK
        if line == config.DIO_PUMP:
            return int(self.pwm_duty >= 1)
        if self.dio_enable >> line & 1:
            return self.dio_value >> line & 1
        return SAFE_LEVELS.get(line, 0)

    def net(self, line: int) -> int:
        """Level the board circuitry sees."""
        return self.board_stuck.get(line, self.pin(line))

    def release_host(self) -> None:
        """The AD2 stopped driving its digital outputs."""
        self.dio_enable = 0
        self.pwm_duty = 0.0
        self.update()

    def press_arm(self) -> None:
        if self.watchdog_alive and not self.panic and not self.latch:
            self.master = True

    @property
    def watchdog_alive(self) -> bool:
        return self._last_edge is not None and (
            self.clock.t - self._last_edge <= config.WATCHDOG_TIMEOUT_S
        )

    def _pump_duty(self) -> float:
        line = config.DIO_PUMP
        stuck = self.board_stuck.get(line, self.pin_stuck.get(line))
        return self.pwm_duty if stuck is None else float(stuck)

    def update(self) -> None:
        t = self.clock.t
        dt, self._last_t = t - self._last_t, t
        heartbeat = self.net(config.DIO_HEARTBEAT)
        if heartbeat and not self._last_hb:
            self._last_edge = t
            self.edges.append(t)
        self._last_hb = heartbeat
        self._spi()
        if self.seal_in_broken and self.watchdog_alive and not self.panic:
            self.master = True
        if not self.watchdog_alive or self.panic or self.latch:
            self.master = False
        wanted = self.master and self.net(config.DIO_RELAY_INHIBIT) != config.RELAY_INHIBIT_ASSERTED
        if wanted != self._contact_target:
            self._contact_target = wanted
            self._contact_due = t + (OPERATE_S if wanted else self.release_s)
        if self.contacts != self._contact_target and t >= self._contact_due:
            self.contacts = self._contact_target
            if not self.contacts:
                self.contacts_opened_at.append(t)
        closed = self.welded or (self.contacts and not self.stuck_open)
        self._one_shot(closed)
        self._bank(dt, closed)
        self.history.append((t, self.bank_v, closed and self.master))
        while self.history and self.history[0][0] < t - HISTORY_S:
            self.history.popleft()

    def _spi(self) -> None:
        """MCP41010: shift while selected, latch on the chip-select rising edge."""
        sck = self.net(config.DIO_POT_SCK)
        rising = sck and not self._sck
        for cs in self.pot_codes:
            if not self.net(cs):
                word, clocks = self._shift.get(cs, (0, 0))
                if rising:
                    word = (word << 1 | self.net(config.DIO_POT_SI)) & 0xFFFF
                    clocks += 1
                self._shift[cs] = (word, clocks)
            elif cs in self._shift:
                word, clocks = self._shift.pop(cs)
                if clocks == 16 and word >> 8 == config.MCP41010_WRITE_COMMAND:
                    self.pot_codes[cs] = word & 0xFF
        self._sck = sck

    def _one_shot(self, closed: bool) -> None:
        trigger = self.net(config.DIO_B_TRIGGER)
        t = self.clock.t
        if trigger and not self._last_trigger:
            self._gate_rise = t
            if closed and self.master and self.bank_v > 1:
                ohm = config.B_OUTPUT_CHAIN_OHM + config.B_SWITCH_ON_OHM + LOAD_OHM
                farad = self.bank_f * self.bank_scale
                self.strikes.append(Strike(t, t + ONE_SHOT_S, self.bank_v, ohm, farad))
                self.bank_v = 0.0
        if self._last_trigger and not trigger:
            self.gate_widths.append(t - self._gate_rise)
            if self.strikes:
                self.strikes[-1].end = min(self.strikes[-1].end, t)
        self._last_trigger = trigger

    def _bank(self, dt: float, closed: bool) -> None:
        if self.b_switch_stuck:
            self.bank_v = 0.0
            return
        target = self._pump_duty() * config.B_RAIL_MAX_V
        if self.bank_runaway and target > 0:
            target = config.B_RAIL_MAX_V
        if target > self.bank_v:
            tau = config.B_CHARGE_CHAIN_OHM * self.bank_f * self.bank_scale
            self.bank_v += (target - self.bank_v) * -math.expm1(-dt / tau)
        else:
            tau = config.B_DECAY_TAU_DIVIDER_S if closed else config.B_DECAY_TAU_BLEED_S
            self.bank_v = max(target, self.bank_v * math.exp(-dt / tau))

    # -- scope -------------------------------------------------------------

    def _state_at(self, times: list[float]) -> list[tuple[float, bool]]:
        points = list(self.history)
        out = []
        index = 0
        for t in times:
            while index + 1 < len(points) and points[index + 1][0] <= t:
                index += 1
            t0, v0, closed = points[index]
            volts = v0
            if index + 1 < len(points) and t > t0:
                t1, v1, _ = points[index + 1]
                volts = v0 + (v1 - v0) * (t - t0) / (t1 - t0)
            out.append((volts, closed))
        return out

    def address(self) -> int:
        if self.mux_stuck is not None:
            return self.mux_stuck
        return self.net(config.DIO_MUX_S0) | self.net(config.DIO_MUX_S1) << 1

    def sample(self, times: list[float]) -> tuple[list[float], list[float]]:
        """Both scope channels as the multiplexer currently routes them."""
        address = self.address()
        state = self._state_at(times)
        gauss = self.random.gauss
        if address == config.MUX_ADDRESS_A:
            channels = []
            for ch, cs in enumerate((config.DIO_POT_CS_A1, config.DIO_POT_CS_A2)):
                clamp = self.pot_codes[cs] / config.MCP41010_MAX_CODE * config.TIER1_FULL_SCALE_A
                if self.clamp_override_a is not None:
                    clamp = self.clamp_override_a
                base = config.MUX_BASELINE_A_V[ch]
                wave = self.waves[ch]
                data = []
                for t, (_, closed) in zip(times, state):
                    amps = 0.0
                    if closed and ch != self.dead_output:
                        amps = wave.volts(t) / config.AWG_VOLTS_PER_AMP * self.gain
                        amps = min(max(amps, -clamp), clamp)
                    data.append(base + amps * config.A_SCOPE_VOLTS_PER_AMP + gauss(0, NOISE_A_V))
                channels.append(data)
            return channels[0], channels[1]
        if address == config.MUX_ADDRESS_B:
            base_v, base_i = config.MUX_BASELINE_B_V
            first, second = [], []
            for t, (volts, _) in zip(times, state):
                level = 0.0 if self.divider_open else volts / config.B_DIVIDER_RATIO
                if self.dead_supply:
                    level = config.B_DEAD_SUPPLY_OUTPUT_V - base_v
                amps = sum(s.current(t) for s in self.strikes)
                first.append(base_v + level + gauss(0, NOISE_B_V))
                second.append(base_i + amps * config.B_SCOPE_VOLTS_PER_AMP + gauss(0, NOISE_B_V))
            return first, second
        return ([gauss(0, NOISE_A_V) for _ in times], [gauss(0, NOISE_A_V) for _ in times])


class SimOperator:
    """Does what it is told, 50 ms later, unless a test says otherwise."""

    def __init__(self, board: SimBoard) -> None:
        self.board = board
        self.refuse: set[Action] = set()
        self.log: list[Action] = []

    def instruct(self, action: Action) -> None:
        self.log.append(action)
        if action in self.refuse:
            return
        board = self.board
        actions = {
            Action.PRESS_ARM: board.press_arm,
            Action.PRESS_PANIC: lambda: setattr(board, "panic", True),
            Action.RELEASE_PANIC: lambda: setattr(board, "panic", False),
        }
        board.clock.at(0.05, actions[action])
