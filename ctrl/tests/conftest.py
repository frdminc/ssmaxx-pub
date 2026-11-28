"""The ``bench`` fixture: a powered-up controller on a simulated board."""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from emulator import config
from emulator.controller import Controller, State
from emulator.faults import ControlFault, FaultCode
from emulator.programs import PROGRAMS
from emulator.scheduler import ASettings, BSettings
from fake_dwf import FakeDwf
from sim_board import SimBoard, SimClock, SimOperator


@dataclass
class Bench:
    clock: SimClock
    board: SimBoard
    dwf: FakeDwf
    operator: SimOperator
    controller: Controller

    def arm(
        self, number: int, a: ASettings | None = None, b: BSettings | None = None
    ) -> None:
        """Arm a program, fitting the bank the program asks for."""
        program = PROGRAMS[number]
        if program.b:
            self.board.bank_f = (b.variant if b else program.b[0]).bank_f
        self.controller.start_program(number, a, b)
        assert self.controller.state is State.ARMED

    def cycles(self, count: int) -> None:
        for _ in range(count):
            assert self.controller.run_cycle()

    def until_fault(self, limit: int = 200) -> FaultCode:
        """Run until the controller faults; fail the test if it never does."""
        with pytest.raises(ControlFault) as caught:
            for _ in range(limit):
                self.controller.run_cycle()
        self.assert_safe()
        return caught.value.code

    def assert_safe(self) -> None:
        """Outputs commanded safe, generators idle and no further heartbeat."""
        board = self.board
        assert self.controller.state in (State.FAULTED, State.STOPPED)
        if not board.disconnected:
            inhibit = board.dio_value >> config.DIO_RELAY_INHIBIT & 1
            assert inhibit == config.RELAY_INHIBIT_ASSERTED
            assert not board.dio_value >> config.DIO_B_TRIGGER & 1
            assert board.pwm_duty == 0
            assert not any(wave.busy(self.clock.now()) for wave in board.waves)
        beats = len(board.edges)
        self.clock.sleep(config.WATCHDOG_TIMEOUT_S + config.RELAY_RELEASE_MAX_S)
        assert len(board.edges) == beats
        assert not board.master and not board.contacts


def make_bench() -> Bench:
    clock = SimClock()
    board = SimBoard(clock)
    dwf = FakeDwf(board)
    operator = SimOperator(board)
    controller = Controller(dwf, operator, clock=clock)
    controller.power_up()
    return Bench(clock, board, dwf, operator, controller)


@pytest.fixture
def bench() -> Bench:
    return make_bench()
