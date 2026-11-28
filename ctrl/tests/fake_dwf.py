"""Stand-in for the ``dwf`` module, wired to :mod:`sim_board`.

Only the class-based calls the controller uses are provided; names and argument
order follow amuramatsu/dwf.  A disconnected device raises ``DWFError``.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from emulator import config
from sim_board import SimBoard, Wave

DIO_LATENCY_S = 50e-6
AWG_LATENCY_S = 100e-6
READ_LATENCY_S = 1e-3


class DWFError(RuntimeError):
    """Same base class as the real wrapper's error."""


class _State(Enum):
    READY = 0
    ARMED = 1
    DONE = 2
    RUNNING = 3
    WAIT = 7


class _Trigger(Enum):
    PC = 1
    ANALOG_OUT1 = 7
    ANALOG_OUT2 = 8


class _Instrument:
    board: SimBoard

    def __init__(self, parent: object = None) -> None:
        self._alive()

    def _alive(self) -> None:
        if self.board.disconnected:
            raise DWFError("device disconnected")


class _AnalogOut(_Instrument):
    STATE = _State
    NODE = Enum("NODE", "CARRIER")
    FUNC = Enum("FUNC", "CUSTOM")
    IDLE = Enum("IDLE", "DISABLE OFFSET INITIAL")

    def autoConfigureSet(self, value: bool) -> None:
        self._alive()

    def close(self) -> None:
        self._alive()
        self.board.waves = [Wave(), Wave()]
        self.board.release_host()

    def _set(self, channel: int, name: str, value: Any) -> None:
        self._alive()
        setattr(self.board.waves[channel], name, value)

    def nodeEnableSet(self, channel: int, node: object, value: bool) -> None:
        self._alive()

    def nodeFunctionSet(self, channel: int, node: object, value: object) -> None:
        self._alive()

    def nodeDataSet(self, channel: int, node: object, data: list[float]) -> None:
        self._set(channel, "samples", tuple(data))

    def nodeFrequencySet(self, channel: int, node: object, hertz: float) -> None:
        self._set(channel, "run", 1 / hertz)

    def nodeAmplitudeSet(self, channel: int, node: object, volts: float) -> None:
        self._set(channel, "amplitude", volts)

    def nodeOffsetSet(self, channel: int, node: object, volts: float) -> None:
        assert volts == 0.0

    def limitationSet(self, channel: int, volts: float) -> None:
        assert volts <= config.AWG_LIMIT_V

    def idleSet(self, channel: int, mode: object) -> None:
        assert mode is self.IDLE.OFFSET

    def runSet(self, channel: int, seconds: float) -> None:
        assert abs(seconds - self.board.waves[channel].run) < 1e-9

    def waitSet(self, channel: int, seconds: float) -> None:
        self._set(channel, "wait", seconds)

    def repeatSet(self, channel: int, count: int) -> None:
        assert count >= 1, "an endless generator run is never allowed"
        self._set(channel, "repeat", count)

    def masterSet(self, channel: int, master: int) -> None:
        self._set(channel, "master", master)

    def configure(self, channel: int, start: bool) -> None:
        self._alive()
        self.board.clock.sleep(AWG_LATENCY_S)
        waves = self.board.waves
        if not start:
            waves[channel].started = None
        elif not self.board.awg_never_starts:
            now = self.board.clock.now()
            for index, wave in enumerate(waves):
                if index == channel or wave.master == channel:
                    wave.started = now

    def reset(self, channel: int = -1) -> None:
        self._alive()
        self.board.waves[channel] = Wave()

    def status(self, channel: int) -> _State:
        self._alive()
        busy = self.board.waves[channel].busy(self.board.clock.now())
        return _State.RUNNING if busy else _State.DONE


class _AnalogIn(_Instrument):
    STATE = _State
    TRIGSRC = _Trigger
    ACQMODE = Enum("ACQMODE", "SINGLE")

    def __init__(self, parent: object = None) -> None:
        super().__init__(parent)
        self.reset()
        self._previous: dict[int, tuple[list[float], list[float]]] = {}

    def reset(self) -> None:
        self._alive()
        self._rate = 1.0
        self._count = 0
        self._source = _Trigger.PC
        self._position = 0.0
        self._trigger_at: float | None = None
        self._data: tuple[list[float], list[float]] | None = None

    def frequencySet(self, hertz: float) -> None:
        self._rate = hertz

    def bufferSizeSet(self, count: int) -> None:
        self._count = count

    def channelEnableSet(self, channel: int, enable: bool) -> None:
        self._alive()

    def channelRangeSet(self, channel: int, volts: float) -> None:
        self._alive()

    def acquisitionModeSet(self, mode: object) -> None:
        self._alive()

    def triggerAutoTimeoutSet(self, seconds: float) -> None:
        assert seconds == 0

    def triggerSourceSet(self, source: _Trigger) -> None:
        self._source = source

    def triggerPositionSet(self, seconds: float) -> None:
        self._position = seconds

    def configure(self, reconfigure: bool, start: bool) -> None:
        self._alive()
        self._trigger_at = None
        self._data = None

    def triggerPC(self) -> None:
        self._alive()
        if self._source is _Trigger.PC:
            self._trigger_at = self.board.clock.now()

    def _pretrigger_s(self) -> float:
        return self._count / self._rate / 2 - self._position

    def status(self, read: bool) -> _State:
        self._alive()
        if self._source is not _Trigger.PC:
            wave = self.board.waves[0 if self._source is _Trigger.ANALOG_OUT1 else 1]
            self._trigger_at = wave.started
        if self._trigger_at is None or self.board.never_done:
            return _State.ARMED
        pre = self._pretrigger_s()
        if self.board.clock.now() < self._trigger_at + self._count / self._rate - pre:
            return _State.ARMED
        return _State.DONE

    def statusData(self, channel: int, count: int) -> tuple[float, ...]:
        self._alive()
        if self._data is None:
            self.board.clock.sleep(READ_LATENCY_S)
            assert self._trigger_at is not None
            first = self._trigger_at - self._pretrigger_s()
            times = [first + i / self._rate for i in range(count)]
            address = self.board.address()
            data = self.board.sample(times)
            if self.board.freeze and address in self._previous:
                data = self._previous[address]
            self._previous[address] = data
            if self.board.flat:
                data = ([data[0][0]] * count, data[1])
            if self.board.clip:
                data = ([v + 3.0 for v in data[0]], data[1])
            if self.board.empty:
                data = ([], [])
            self._data = data
        return tuple(self._data[channel])

    def statusAutotriggered(self) -> bool:
        self._alive()
        return False


class _DigitalIO(_Instrument):
    def __init__(self, parent: object = None) -> None:
        super().__init__(parent)
        self._value = 0
        self._enable = 0
        self._latched = 0

    def outputEnableSet(self, mask: int) -> None:
        self._alive()
        self._enable = mask

    def outputSet(self, value: int) -> None:
        self._alive()
        self._value = value

    def configure(self) -> None:
        self._alive()
        self.board.clock.sleep(DIO_LATENCY_S)
        self.board.dio_value, self.board.dio_enable = self._value, self._enable
        self.board.update()

    def status(self) -> None:
        self._alive()
        self._latched = sum(self.board.pin(line) << line for line in range(16))

    def inputStatus(self) -> int:
        self._alive()
        return self._latched


class _DigitalOut(_Instrument):
    TYPE = Enum("TYPE", "PULSE")
    IDLE = Enum("IDLE", "INIT LOW HIGH HiZ")

    def __init__(self, parent: object = None) -> None:
        super().__init__(parent)
        self._enabled = False
        self._duty = 0.0

    def internalClockInfo(self) -> float:
        return 100e6

    def enableSet(self, line: int, enable: bool) -> None:
        self._alive()
        assert line == config.DIO_PUMP
        self._enabled = enable

    def typeSet(self, line: int, kind: object) -> None:
        self._alive()

    def idleSet(self, line: int, mode: object) -> None:
        self._alive()

    def dividerSet(self, line: int, divider: int) -> None:
        self._alive()

    def counterSet(self, line: int, low: int, high: int) -> None:
        self._duty = high / (low + high)

    def configure(self, start: bool) -> None:
        self._alive()
        self.board.pwm_duty = self._duty if start and self._enabled else 0.0
        self.board.update()


class FakeDwf:
    """Module-like object handed to the controller in place of ``dwf``."""

    DWFError = DWFError

    def __init__(self, board: SimBoard) -> None:
        for name, base in (
            ("DwfAnalogOut", _AnalogOut),
            ("DwfAnalogIn", _AnalogIn),
            ("DwfDigitalIO", _DigitalIO),
            ("DwfDigitalOut", _DigitalOut),
        ):
            setattr(self, name, type(name, (base,), {"board": board}))

    def disconnect(self, board: SimBoard) -> None:
        """Pull the USB cable: outputs release, a running generator keeps going."""
        board.disconnected = True
        board.release_host()
