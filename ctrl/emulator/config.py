"""Every constant the controller uses, in one place.

Section numbers refer to ``docs/ad2-stimulator-build-bible.md`` rev 3.

Three kinds of value live here and the comments say which is which:

* **bible** - a number stated in the build bible;
* **rev 1** - a rule stated only in an earlier revision of the bible;
* **assumed** - a skeleton placeholder the bible does not fix.  Every
  ``assumed`` value must be confirmed or measured on the bench before the
  code drives real hardware (see ``ctrl/README.md``).

Units are encoded in the names: ``_S`` seconds, ``_HZ`` hertz, ``_A`` amps,
``_V`` volts, ``_OHM`` ohms, ``_F`` farads, ``_J`` joules, ``_VS`` volt-seconds.
"""

from __future__ import annotations

from typing import Final

# ---------------------------------------------------------------------------
# Channel A (section 2, section 8)
# ---------------------------------------------------------------------------

A_CURRENT_MAX_A: Final = 0.100  # bible
A_SERIES_OHM: Final = 102.0  # bible: 2 x 51 ohm
A_TURNS_RATIO: Final = 18.25  # bible: n locked
A_RAIL_V: Final = 15.0  # bible
A_V_PRI_WORST_V: Final = 13.4  # bible: drive voltage behind the width cap
A_VOLT_SECOND_LIMIT_VS: Final = 17.7e-3  # bible: design limit, 0-to-peak
A_VOLT_SECOND_SATURATION_VS: Final = 23.6e-3  # bible: saturation budget
A_UNCONDITIONAL_WIDTH_CAP_S: Final = 1.32e-3  # bible: V*s-safe for any load
A_COMPLIANCE_MAX_V: Final = 150.0  # bible: program compliance window
A_COMPLIANCE_HI_LONG_PULSE_V: Final = 85.0  # bible: Hi widths above the cap

HI_RATE_MIN_HZ: Final = 20.0
HI_RATE_MAX_HZ: Final = 4000.0
HI_WIDTH_MIN_S: Final = 50e-6
HI_WIDTH_MAX_S: Final = 2e-3
LO_RATE_MIN_HZ: Final = 1.0
LO_RATE_MAX_HZ: Final = 100.0
LO_WIDTH_MIN_S: Final = 0.3e-3
LO_WIDTH_MAX_S: Final = 3.8e-3

PERIOD_FILL_MAX: Final = 0.9  # rev 1: sum of phases + gaps <= 0.9 T
A_OUTPUT_FUSE_RMS_A: Final = 0.063  # bible: time-lag output fuse
A_TIER2_TRIP_A: Final = 0.160  # bible: Tier-2, output referred
A_TIER1_FACTOR_MIN: Final = 1.6  # bible: Tier-1 tracks 1.6-2 x setpoint
A_TIER1_FACTOR_MAX: Final = 2.0
A_TIER1_FACTOR: Final = A_TIER1_FACTOR_MIN
A_DETECTION_FLOOR_A: Final = 0.005  # bible: readback detection floor
A_ACCURACY_FLOOR_A: Final = 0.060  # bible: +/-5 % only from about here
A_ACCURACY_TOLERANCE: Final = 0.05  # bible (ACC-2)
A_FAULT_ENERGY_CEILING_J: Final = 0.5  # bible: FAULT-4 absolute ceiling

# Shape parameters.
TRIPHASIC_OUTER_AMPLITUDE: Final = 0.5  # assumed: +1/2, -1, +1/2
RECOVERY_WIDTH_FRACTION: Final = 0.30  # bible program 5: 30 % width
INTERPHASE_GAP_S: Final = 0.0  # assumed: bible gives no gap
PAIR_GAP_S: Final = 1e-3  # assumed: gap inside a program-10 pair

# ---------------------------------------------------------------------------
# Channel B (section 3, section 8)
# ---------------------------------------------------------------------------

B_STORAGE_MIN_V: Final = 300.0
B_STORAGE_MAX_V: Final = 1500.0  # bible: bank clamp nominal
B_CLAMP_WORST_V: Final = 1575.0  # bible: assumed clamp maximum
B_OVERVOLTAGE_TRIP_V: Final = 1550.0  # bible: hardware comparator level
B_RAIL_MAX_V: Final = 1680.0  # bible: rail maximum with clamps
B_BANK_POSITIONS_F: Final = (1.0e-9, 2.2e-9, 3.3e-9)
B_BANK_MAX_F: Final = 6.5e-9
B_BANK_TOLERANCE: Final = 0.10
B_ENERGY_MIN_J: Final = 0.05e-3
B_ENERGY_NOMINAL_MAX_J: Final = 0.5 * B_BANK_MAX_F * B_STORAGE_MAX_V**2  # 7.3 mJ
B_ENERGY_ABSOLUTE_MAX_J: Final = 8.9e-3  # bible: tolerance worst case
B_RATE_MIN_HZ: Final = 0.05
B_RATE_MAX_HZ: Final = 30.0
B_COMBO_RATE_MAX_HZ: Final = 0.25  # bible program 9
B_LOCKOUT_S: Final = 1.0  # bible program 9: A/B sequential lockout

B_OUTPUT_CHAIN_OHM: Final = 23_500.0
B_SWITCH_ON_OHM: Final = 450.0
B_LOAD_MIN_OHM: Final = 500.0
B_LOAD_MAX_OHM: Final = 10_000.0
B_PEAK_CURRENT_CEILING_A: Final = 0.084  # bible: one resistor shorted
B_CHARGE_CHAIN_OHM: Final = 1.2e6
B_SUSTAINED_MAX_A: Final = 1.85e-3
B_GATE_ON_S: Final = 1.5e-3  # bible: on-time >= 1.5 ms
B_GATE_CAP_S: Final = 2.0e-3  # bible: hardware one-shot cap
B_PUMP_OFF_LEAD_S: Final = 100e-6  # bible S3
B_PREFIRE_TOLERANCE: Final = 0.05  # bible B13
B_DOSE_TOLERANCE: Final = 0.10  # bible E-1
B_BANK_SAFE_V: Final = 5.0  # bible S2

B_DIVIDER_TOP_OHM: Final = 8 * 5.1e6  # bible calls the string 40 Mohm
B_DIVIDER_TAP_OHM: Final = 43e3
B_DIVIDER_RATIO: Final = (B_DIVIDER_TOP_OHM + B_DIVIDER_TAP_OHM) / B_DIVIDER_TAP_OHM
B_SHUNT_OHM: Final = 20.0
B_ISOLATOR_FULL_SCALE_V: Final = 2.0
B_DEAD_SUPPLY_OUTPUT_V: Final = -2.6  # bible B14: dead D3 battery signature
B_DEAD_SUPPLY_THRESHOLD_V: Final = -2.0  # assumed decision level

B_BANK_ID_TOLERANCE: Final = 0.15  # assumed
B_BANK_ID_CAPTURE_S: Final = 0.060
B_BANK_ID_TARGET_V: Final = 300.0  # assumed: lowest legal storage voltage
B_DECAY_TAU_BLEED_S: Final = 0.034  # bible B-RES
B_DECAY_TAU_DIVIDER_S: Final = 0.286  # bible B-RES
B_DECAY_FIT_TOLERANCE: Final = 0.30  # assumed
B_DECAY_OBSERVE_S: Final = 0.050  # assumed

B_CHARGE_TIMEOUT_S: Final = 0.5  # assumed: about 60 tau of the largest bank
B_CHARGE_PROGRESS_FRACTION: Final = 0.5  # assumed
B_IDLE_CURRENT_FLOOR_A: Final = 2.5e-3  # assumed: above the 1.85 mA chain limit
B_ONSET_FLOOR_A: Final = 4e-3  # assumed: pulse onset detector
B_ONSET_MAX_S: Final = 3e-3  # assumed: trigger-to-pulse latency bound
B_PEAK_MARGIN: Final = 0.15  # assumed: peak-current acceptance margin
B_ENERGY_SETPOINT_MARGIN: Final = 0.25  # assumed

PUMP_PWM_HZ: Final = 20e3  # assumed
PUMP_REGULATOR_GAIN: Final = 0.3  # assumed
PUMP_DUTY_HEADROOM: Final = 1.04  # assumed: duty never aims above this x setpoint

# ---------------------------------------------------------------------------
# Controller (section 5)
# ---------------------------------------------------------------------------

HEARTBEAT_INTERVAL_MIN_S: Final = 0.025
HEARTBEAT_INTERVAL_MAX_S: Final = 0.050
CYCLE_TARGET_S: Final = 0.040  # assumed: inside the 25-50 ms contract
WATCHDOG_TIMEOUT_S: Final = 0.150
RELAY_RELEASE_TYPICAL_S: Final = 0.015
RELAY_RELEASE_MAX_S: Final = 0.050
HOST_STALL_CEILING_S: Final = 0.250

SCOPE_SAMPLE_RATE_HZ: Final = 200e3
SCOPE_BUFFER_MAX_SAMPLES: Final = 16_384
SCOPE_RANGE_V: Final = 5.0  # assumed: peak-to-peak range setting
SCOPE_CLIP_V: Final = 2.45  # assumed: |sample| at or above this is clipped
BURST_WINDOW_S: Final = 0.030  # assumed: bursts are gated to acquisitions
PRETRIGGER_S: Final = 0.001
POSTTRIGGER_S: Final = 0.001
B_PREREAD_WINDOW_S: Final = 0.001
B_FIRE_WINDOW_S: Final = 0.005
ACQUISITION_TIMEOUT_MARGIN_S: Final = 0.008
ACQUISITION_POLL_S: Final = 0.0005

AWG_BUFFER_SAMPLES: Final = 1024  # bible C4: about 1k per generator
AWG_MIN_SAMPLES_PER_PHASE: Final = 2
AWG_CHANNELS: Final = (0, 1)
CHANNEL_NAMES: Final = ("A1", "A2")

MUX_SIGNATURE_PERIOD_CYCLES: Final = 25
MUX_ADDRESS_A: Final = 0  # bible: board pulls default to the A pair
MUX_ADDRESS_B: Final = 3  # assumed wiring: exercises both address bits
# Idle baseline of (scope CH1, scope CH2) for each pair: assumed emulator offsets.
MUX_BASELINE_A_V: Final = (0.100, 0.150)
MUX_BASELINE_B_V: Final = (0.400, 0.250)
MUX_SIGNATURE_TOLERANCE_V: Final = 0.025  # assumed

# Event comparison (assumed detector settings; tune to the measured noise).
DETECT_SMOOTH_SAMPLES: Final = 5
DETECT_MIN_RUN_SAMPLES: Final = 3
DETECT_ALIGN_GUARD_S: Final = 15e-6
DETECT_PRESENCE_FRACTION: Final = 0.5
ACCURACY_NOISE_ALLOWANCE_A: Final = 0.0015
NET_CHARGE_FLOOR_C: Final = 1.0e-6
NET_CHARGE_FRACTION: Final = 0.05

# S2 probes and operator waits (assumed).
PROBE_CURRENT_A: Final = 0.012
PROBE_RATE_HZ: Final = 200.0
PROBE_WIDTH_S: Final = 200e-6
TIER1_TEST_THRESHOLD_A: Final = 0.020
TIER1_TEST_BELOW_A: Final = 0.012
TIER1_TEST_ABOVE_A: Final = 0.035
TIER1_TEST_TOLERANCE: Final = 0.20
OPERATOR_TIMEOUT_S: Final = 30.0

# MCP41010 (section 2 limiters, section 5).
MCP41010_WRITE_COMMAND: Final = 0x11  # datasheet: write data, potentiometer 0
MCP41010_MAX_CODE: Final = 255
TIER1_FULL_SCALE_A: Final = 0.200  # assumed calibration: code 255 threshold

# ---------------------------------------------------------------------------
# LV emulator analogue scaling (all assumed; set at commissioning)
# ---------------------------------------------------------------------------

AWG_VOLTS_PER_AMP: Final = 10.0  # 100 mA equivalent output = 1.0 V on the AWG
AWG_LIMIT_V: Final = A_CURRENT_MAX_A * AWG_VOLTS_PER_AMP * 1.05
A_SCOPE_VOLTS_PER_AMP: Final = 10.0
B_SCOPE_VOLTS_PER_AMP: Final = B_SHUNT_OHM
DEFAULT_LOAD_OHM: Final = 750.0  # bible: "100 mA into 750 ohm + 102 ohm"

# ---------------------------------------------------------------------------
# DIO assignment (section 5: 12 of 16).  Bit numbers are assumed.
# ---------------------------------------------------------------------------

DIO_HEARTBEAT: Final = 0
DIO_RELAY_INHIBIT: Final = 1
DIO_POT_SCK: Final = 2
DIO_POT_SI: Final = 3
DIO_POT_CS_A1: Final = 4
DIO_POT_CS_A2: Final = 5
DIO_PUMP: Final = 6
DIO_B_TRIGGER: Final = 7
DIO_MUX_S0: Final = 8
DIO_MUX_S1: Final = 9
DIO_PANIC_SENSE: Final = 10
DIO_LATCH_STATUS: Final = 11

RELAY_INHIBIT_ASSERTED: Final = 1  # assumed polarity; board pull asserts it
PANIC_SENSE_OK: Final = 1  # assumed: pressed or broken wire reads 0
LATCH_STATUS_OK: Final = 1  # assumed: tripped or broken wire reads 0

# Controller choices not stated by the bible (assumed).
DEFAULT_CURRENT_A: Final = 0.020  # gentlest default that stays observable
FRAME_MARGIN: Final = 1.02  # spare buffer time so the last sample is zero
DEMAG_FREQUENCY_HZ: Final = 50.0
DEMAG_DURATION_S: Final = 0.1
ARM_SETTLE_CYCLES: Final = 4  # beating cycles before and after a relay change
BANK_DRAIN_TIMEOUT_S: Final = 1.0
CYCLE_MARGIN_S: Final = 0.001
