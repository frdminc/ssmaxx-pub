"""Fault codes and exceptions.

A :class:`ControlFault` always ends the session: the controller runs the S4
stop sequence, stops writing the heartbeat and requires a fresh S1 and S2.
"""

from __future__ import annotations

from enum import Enum


class FaultCode(Enum):
    """Why the controller latched a fault."""

    PANIC = "panic"
    SCR_LATCH = "scr_latch"
    DIO_READBACK = "dio_readback"
    HEARTBEAT_OVERRUN = "heartbeat_overrun"
    UNOBSERVED = "unobserved"
    UNEXPECTED_EVENT = "unexpected_event"
    OVER_LIMIT = "over_limit"
    CHARGE_IMBALANCE = "charge_imbalance"
    DOSE_MISMATCH = "dose_mismatch"
    ENERGY_LIMIT = "energy_limit"
    FROZEN_RECORD = "frozen_record"
    STALE_RECORD = "stale_record"
    CLIPPED = "clipped"
    MUX_SIGNATURE = "mux_signature"
    DEAD_D3_SUPPLY = "dead_d3_supply"
    BANK_OVERVOLTAGE = "bank_overvoltage"
    BANK_CHARGE_TIMEOUT = "bank_charge_timeout"
    BANK_NOT_SAFE = "bank_not_safe"
    BANK_ID_MISMATCH = "bank_id_mismatch"
    TIER1_UNVERIFIED = "tier1_unverified"
    WELDED_CONTACT = "welded_contact"
    RELAY_NOT_CLOSING = "relay_not_closing"
    PANIC_CHECK_FAILED = "panic_check_failed"
    RESTART_ON_RELEASE = "restart_on_release"
    DEVICE_LOST = "device_lost"


class ControlFault(Exception):
    """A condition that must stop the session."""

    def __init__(self, code: FaultCode, detail: str = "") -> None:
        super().__init__(f"{code.value}: {detail}" if detail else code.value)
        self.code = code
        self.detail = detail


class DeviceLost(ControlFault):
    """The AD2 stopped answering (USB loss, driver error, not found)."""

    def __init__(self, detail: str = "") -> None:
        super().__init__(FaultCode.DEVICE_LOST, detail)


class EnvelopeError(ValueError):
    """Requested parameters fall outside the bible envelopes; nothing ran."""


class NotArmed(RuntimeError):
    """An operation was requested in a controller state that forbids it."""


class ArmRefused(RuntimeError):
    """The program cannot be armed with the hardware the design provides."""
