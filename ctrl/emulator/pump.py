"""Slow digital trim of the charge-pump duty from the measured bank voltage."""

from __future__ import annotations

from . import config


class PumpRegulator:
    """Integral regulator with a hard duty ceiling tied to the setpoint."""

    def __init__(self, setpoint_v: float) -> None:
        if not 0 < setpoint_v <= config.B_STORAGE_MAX_V:
            raise ValueError("setpoint outside the storage range")
        self.setpoint_v: float = setpoint_v
        self.ceiling: float = setpoint_v * config.PUMP_DUTY_HEADROOM / config.B_RAIL_MAX_V
        self.duty: float = setpoint_v / config.B_RAIL_MAX_V

    def update(self, measured_v: float) -> float:
        """Return the next duty for the latest bank measurement."""
        error = (self.setpoint_v - measured_v) / config.B_RAIL_MAX_V
        self.duty = min(max(self.duty + config.PUMP_REGULATOR_GAIN * error, 0.0), self.ceiling)
        return self.duty
