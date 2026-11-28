"""Thin AD2 layer over the ``dwf`` package (pip ``dwf``, amuramatsu/dwf).

The module object is injected, so tests substitute a simulated ``dwf``.  Only
the class-based API is used.  Two upstream defects are avoided on purpose:
``DwfDigitalIO.reset`` (NameError, upstream issue 9) and
``DwfDigitalIO.outputEnableInfo`` (ArgumentError, upstream issue 10).
"""

from __future__ import annotations

import time
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, Protocol

from . import config
from .faults import ControlFault, DeviceLost, FaultCode
from .waveforms import ChannelPlan


class Clock(Protocol):
    """Time source, injectable for tests."""

    def now(self) -> float: ...

    def sleep(self, seconds: float) -> None: ...


class RealClock:
    """Monotonic wall clock."""

    def now(self) -> float:
        return time.monotonic()

    def sleep(self, seconds: float) -> None:
        if seconds > 0:
            time.sleep(seconds)


@dataclass(frozen=True)
class ScopeRecord:
    """One two-channel acquisition."""

    pair: str  # "A" or "B"
    rate_hz: float
    ch1: tuple[float, ...]
    ch2: tuple[float, ...]
    pretrigger: int  # samples before the trigger
    requested: int
    armed_at_s: float
    autotriggered: bool


class Ad2:
    """The instruments the controller uses, all on one device handle."""

    def __init__(self, dwf: Any, clock: Clock) -> None:
        self._dwf = dwf
        self._clock = clock
        self._ao: Any = None
        self._ai: Any = None
        self._dio: Any = None
        self._do: Any = None
        self._requested = 0
        self._pretrigger = 0
        self._armed_at = 0.0

    @property
    def is_open(self) -> bool:
        return self._ao is not None

    @contextmanager
    def _guard(self) -> Iterator[None]:
        if not self.is_open:
            raise DeviceLost("device is not open")
        try:
            yield
        except (RuntimeError, OSError) as error:  # DWFError is a RuntimeError
            raise DeviceLost(str(error)) from error

    def open(self) -> None:
        """Open the first device; configuration is applied only on demand."""
        self.close()
        try:
            ao = self._dwf.DwfAnalogOut()
            ao.autoConfigureSet(False)
            self._ai = self._dwf.DwfAnalogIn(ao)
            self._dio = self._dwf.DwfDigitalIO(ao)
            self._do = self._dwf.DwfDigitalOut(ao)
            self._ao = ao
        except (RuntimeError, OSError) as error:
            raise DeviceLost(str(error)) from error

    def close(self) -> None:
        """Release the handle; errors from a dead device are ignored."""
        ao, self._ao = self._ao, None
        if ao is not None:
            try:
                ao.close()
            except (RuntimeError, OSError):
                pass

    # -- digital -----------------------------------------------------------

    def dio_write(self, value: int, enable_mask: int) -> None:
        """Set output levels first, then enable, then apply."""
        with self._guard():
            self._dio.outputSet(value)
            self._dio.outputEnableSet(enable_mask)
            self._dio.configure()

    def dio_read(self) -> int:
        """Pin levels of all DIO lines, outputs included."""
        with self._guard():
            self._dio.status()
            return int(self._dio.inputStatus())

    def pump_pwm(self, duty: float) -> None:
        """Hardware PWM on the pump line; zero releases it (board pulls low)."""
        with self._guard():
            line = config.DIO_PUMP
            if duty <= 0:
                self._do.enableSet(line, False)
                self._do.configure(False)
                return
            total = int(self._do.internalClockInfo() / config.PUMP_PWM_HZ)
            high = min(max(int(round(duty * total)), 1), total - 1)
            self._do.enableSet(line, True)
            self._do.typeSet(line, self._dwf.DwfDigitalOut.TYPE.PULSE)
            self._do.idleSet(line, self._dwf.DwfDigitalOut.IDLE.LOW)
            self._do.dividerSet(line, 1)
            self._do.counterSet(line, total - high, high)
            self._do.configure(True)

    # -- analogue out ------------------------------------------------------

    def awg_load(self, plan: ChannelPlan) -> None:
        """Program one channel with a finite, self-terminating burst."""
        if abs(plan.amplitude_v) > config.AWG_LIMIT_V or plan.repeat < 1:
            raise ControlFault(FaultCode.OVER_LIMIT, "burst plan exceeds the AWG limit")
        with self._guard():
            ao, ch = self._ao, plan.channel
            node = ao.NODE.CARRIER
            ao.nodeEnableSet(ch, node, True)
            ao.nodeFunctionSet(ch, node, ao.FUNC.CUSTOM)
            ao.nodeDataSet(ch, node, list(plan.samples))
            ao.nodeFrequencySet(ch, node, plan.frequency_hz)
            ao.nodeAmplitudeSet(ch, node, plan.amplitude_v)
            ao.nodeOffsetSet(ch, node, 0.0)
            ao.limitationSet(ch, config.AWG_LIMIT_V)
            ao.idleSet(ch, ao.IDLE.OFFSET)  # drive 0 V when idle, never float
            ao.runSet(ch, plan.run_s)
            ao.waitSet(ch, plan.wait_s)
            ao.repeatSet(ch, plan.repeat)  # never 0: 0 means forever

    def awg_start(self, channels: Sequence[int]) -> None:
        """Start the loaded channels together; channel 0 is the master."""
        with self._guard():
            master = config.AWG_CHANNELS[0]
            if master not in channels:
                for channel in channels:
                    self._ao.configure(channel, True)
                return
            for channel in channels:
                if channel != master:
                    self._ao.masterSet(channel, master)
                    self._ao.configure(channel, False)
            self._ao.configure(master, True)

    def awg_stop(self) -> None:
        """Stop and reset both generators."""
        with self._guard():
            for channel in config.AWG_CHANNELS:
                self._ao.configure(channel, False)
                self._ao.reset(channel)
                self._ao.configure(channel, False)

    def awg_running(self) -> bool:
        with self._guard():
            busy = (self._ao.STATE.RUNNING, self._ao.STATE.WAIT, self._ao.STATE.ARMED)
            return any(self._ao.status(ch) in busy for ch in config.AWG_CHANNELS)

    # -- scope -------------------------------------------------------------

    def scope_arm(self, window_s: float, awg_channel: int | None = None) -> None:
        """Arm a single acquisition of ``window_s`` after a short pre-trigger."""
        with self._guard():
            ai = self._ai
            rate = config.SCOPE_SAMPLE_RATE_HZ
            extra = config.PRETRIGGER_S + config.POSTTRIGGER_S
            count = int(round((window_s + extra) * rate))
            if count > config.SCOPE_BUFFER_MAX_SAMPLES:
                raise ControlFault(FaultCode.UNOBSERVED, "window exceeds the scope buffer")
            ai.reset()
            ai.frequencySet(rate)
            ai.bufferSizeSet(count)
            for channel in (0, 1):
                ai.channelEnableSet(channel, True)
                ai.channelRangeSet(channel, config.SCOPE_RANGE_V)
            ai.acquisitionModeSet(ai.ACQMODE.SINGLE)
            ai.triggerAutoTimeoutSet(0)  # never auto-trigger
            # Generator trigger instant relative to its wait time: verify on the bench.
            sources = (ai.TRIGSRC.ANALOG_OUT1, ai.TRIGSRC.ANALOG_OUT2)
            ai.triggerSourceSet(ai.TRIGSRC.PC if awg_channel is None else sources[awg_channel])
            # Position is measured from the buffer middle: verify on the bench.
            ai.triggerPositionSet(count / rate / 2 - config.PRETRIGGER_S)
            ai.configure(True, True)
            self._requested = count
            self._pretrigger = int(round(config.PRETRIGGER_S * rate))
            self._armed_at = self._clock.now()
        self._clock.sleep(config.PRETRIGGER_S)  # let the pre-trigger fill

    def scope_trigger(self) -> None:
        with self._guard():
            self._ai.triggerPC()

    def scope_read(self, pair: str, window_s: float) -> ScopeRecord:
        """Wait for completion; a scope that never finishes is ``UNOBSERVED``."""
        deadline = self._clock.now() + window_s + config.ACQUISITION_TIMEOUT_MARGIN_S
        with self._guard():
            while self._ai.status(True) != self._ai.STATE.DONE:
                if self._clock.now() > deadline:
                    raise ControlFault(FaultCode.UNOBSERVED, "acquisition never completed")
                self._clock.sleep(config.ACQUISITION_POLL_S)
            ch1 = tuple(self._ai.statusData(0, self._requested))
            ch2 = tuple(self._ai.statusData(1, self._requested))
            auto = bool(self._ai.statusAutotriggered())
        return ScopeRecord(
            pair=pair,
            rate_hz=config.SCOPE_SAMPLE_RATE_HZ,
            ch1=ch1,
            ch2=ch2,
            pretrigger=self._pretrigger,
            requested=self._requested,
            armed_at_s=self._armed_at,
            autotriggered=auto,
        )
