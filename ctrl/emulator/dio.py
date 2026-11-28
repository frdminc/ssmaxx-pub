"""The section 5 DIO budget: shadow register, readback, digipots, mux, heartbeat."""

from __future__ import annotations

from . import config
from .device import Ad2, Clock
from .faults import ControlFault, FaultCode

# Safe levels equal the board pulls assumed while the AD2 is open or unpowered.
SAFE_LEVELS: dict[int, int] = {
    config.DIO_HEARTBEAT: 0,
    config.DIO_RELAY_INHIBIT: config.RELAY_INHIBIT_ASSERTED,
    config.DIO_POT_SCK: 0,
    config.DIO_POT_SI: 0,
    config.DIO_POT_CS_A1: 1,
    config.DIO_POT_CS_A2: 1,
    config.DIO_B_TRIGGER: 0,
    config.DIO_MUX_S0: 0,
    config.DIO_MUX_S1: 0,
}
OUTPUT_MASK = sum(1 << line for line in SAFE_LEVELS)  # pump is driven by PWM
MUX_ADDRESS = {"A": config.MUX_ADDRESS_A, "B": config.MUX_ADDRESS_B}


class DigitalLines:
    """Writes go through a shadow register and can be read back."""

    def __init__(self, ad2: Ad2) -> None:
        self._ad2 = ad2
        self._shadow = dict(SAFE_LEVELS)

    def level(self, line: int) -> int:
        return self._shadow[line]

    def _apply(self) -> None:
        value = sum(level << line for line, level in self._shadow.items())
        self._ad2.dio_write(value, OUTPUT_MASK)

    def write(self, line: int, level: int) -> None:
        if line not in self._shadow:
            raise KeyError(f"DIO {line} is not a controller output")
        self._shadow[line] = 1 if level else 0
        self._apply()

    def initialise_safe(self) -> None:
        """Drive every output to its board-pull level."""
        self._shadow = dict(SAFE_LEVELS)
        self._apply()

    def verify(self) -> None:
        """Every driven line must read back as commanded."""
        pins = self._ad2.dio_read()
        wrong = [ln for ln, lv in self._shadow.items() if (pins >> ln) & 1 != lv]
        if wrong:
            raise ControlFault(FaultCode.DIO_READBACK, f"lines {wrong} read back wrong")

    def check_interlocks(self, allow_panic: bool = False) -> bool:
        """Raise on latch trip or panic; return True while panic reads pressed."""
        pins = self._ad2.dio_read()
        panic = (pins >> config.DIO_PANIC_SENSE) & 1 != config.PANIC_SENSE_OK
        if (pins >> config.DIO_LATCH_STATUS) & 1 != config.LATCH_STATUS_OK:
            raise ControlFault(FaultCode.SCR_LATCH, "over-limit latch reads tripped")
        if panic and not allow_panic:
            raise ControlFault(FaultCode.PANIC, "panic sense reads pressed or open")
        return panic

    def relays_allow(self, allow: bool) -> None:
        asserted = config.RELAY_INHIBIT_ASSERTED
        self.write(config.DIO_RELAY_INHIBIT, 1 - asserted if allow else asserted)

    def select_mux(self, pair: str) -> None:
        address = MUX_ADDRESS[pair]
        self._shadow[config.DIO_MUX_S0] = address & 1
        self._shadow[config.DIO_MUX_S1] = (address >> 1) & 1
        self._apply()
        self.verify()

    def write_digipot(self, cs_line: int, code: int) -> None:
        """Bit-bang one 16-bit MCP41010 write (MSB first, latch on CS rise)."""
        if not 0 <= code <= config.MCP41010_MAX_CODE:
            raise ValueError("digipot code out of range")
        word = (config.MCP41010_WRITE_COMMAND << 8) | code
        self.write(cs_line, 0)
        for bit in range(15, -1, -1):
            self.write(config.DIO_POT_SI, (word >> bit) & 1)
            self.write(config.DIO_POT_SCK, 1)
            self.write(config.DIO_POT_SCK, 0)
        self.write(cs_line, 1)
        self.write(config.DIO_POT_SI, 0)


def tier1_code(threshold_a: float) -> int:
    """Wiper code for a Tier-1 threshold, rounded down so it never reads high."""
    code = int(threshold_a / config.TIER1_FULL_SCALE_A * config.MCP41010_MAX_CODE)
    return min(max(code, 0), config.MCP41010_MAX_CODE)


def tier1_threshold(setpoint_a: float) -> float:
    """Operating Tier-1 threshold: tracks the setpoint, never above Tier-2."""
    return min(config.A_TIER1_FACTOR * setpoint_a, config.A_TIER2_TRIP_A)


class Heartbeat:
    """AC-coupled watchdog contract: one edge per completed, valid cycle.

    The line toggles on each :meth:`beat`.  Beats are 25-50 ms apart; a late
    beat is refused (nothing is written) and raised as a fault.
    """

    def __init__(self, lines: DigitalLines, clock: Clock) -> None:
        self._lines = lines
        self._clock = clock
        self._last: float | None = None
        self.count = 0

    def reset(self) -> None:
        """Forget timing (used around non-cycle operations and after stop)."""
        self._last = None

    def check_not_stalled(self) -> None:
        if self._last is not None:
            age = self._clock.now() - self._last
            if age > config.HEARTBEAT_INTERVAL_MAX_S:
                raise ControlFault(FaultCode.HEARTBEAT_OVERRUN, f"{age * 1e3:.0f} ms since beat")

    def beat(self) -> None:
        """Call only at the end of a cycle in which every check passed."""
        if self._last is not None:
            early = self._last + config.HEARTBEAT_INTERVAL_MIN_S - self._clock.now()
            if early > 0:
                self._clock.sleep(early)
        self.check_not_stalled()
        stamp = self._clock.now()
        self._lines.write(config.DIO_HEARTBEAT, 1 - self._lines.level(config.DIO_HEARTBEAT))
        self._lines.verify()
        self._last = stamp
        self.count += 1
