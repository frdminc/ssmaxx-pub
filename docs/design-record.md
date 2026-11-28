# AD2 Stimulator — Design Record

**Project:** A two-channel stimulation-device test instrument and waveform reference source driven by a Digilent Analog
Discovery 2: CH-A (constant-current biphasic/triphasic, stereo pair A1/A2)
and CH-B (high-voltage capacitive-discharge output into a resistive dummy load).
Covers the full capability envelope of the three reference device classes.

**Status:** Revision 3, 2026-11-27 — design review (CH-A/CH-B/
ISO/SAFE/BOM NEEDS-WORK, CTRL/tests/WF SOUND-WITH-CHANGES) folded in on top
of rev 2. Key rev-3 changes: V·s limit restated honestly (script cannot
enforce it in a current loop; unconditional width cap 1.32 ms; upgrade path
corrected to 230 V:12.6 V so n stays 18.25), Tier-2 gets its own second
shunt with fail-over bias, rail fuses + 16.5 V crowbar per channel, CH-B
divider tap 43 kΩ for the AMC1311B (2 V FS — rev 2 sized for the wrong
isolator), gate drive moved to fibre + D3-battery driver (VOM1271
disqualified: 353 µs rise, 707 Vpk), CCFL pump moved onto the D3 battery
behind an HV reed (pump class has no rated barrier), panic chain reworked
(seal-in master relay; enough poles; no restart on release), relay plan
re-based on Form A/Form B reality (≥6 relays), doubler diodes ≥3 kV,
charge-chain resistors PR02/VR37 (VR37 has no 4.7 kΩ), B-RES observable
changed to bank-decay check, 63 mA output fuse added, ordering plan fixed
(Dynaload cannot be the A dummy load; GEN300-17 hazard; microwave-cap
scrounge line struck). Design review disposition summary in Appendix C.

**Review status:** The design review has recorded the decisions and open questions below.

---

## 1. System Overview

```
                    PC/USB (D0)                      Load side
 ┌──────────────────────────────────────────┐   ┌──────────────────────────┐
 │ AD2: AWG1→A1 booster  AWG2→A2 booster    │   │ A1: 100 mA biphasic      │
 │     DIO (3.3 V): heartbeat, relay,        │   │     triphasic CC, DC-    │
 │     digipots (3.3 V), pump PWM, B trig,   │   │     blocked, ≤274 V      │
 │     mux address, panic sense, latch status │   │     fault ceiling        │
 │     Scope ← 74HCT4052 mux ← 4× isolators   │   │ A2: identical            │
 │ ±15 V linear rails + 12 V aux (D0)        │   │ B: 300–1500 V storage,   │
 │ 555 watchdog (AC-coupled) + dual-pole NC  │   │    ≤8.9 mJ/pulse,        │
 │ panic footswitch (coils AND rails/pump)   │   │    ≤1.85 mA sustained    │
 └──────────────────────────────────────────┘   └──────────────────────────┘
```

Four galvanic domains: D0 (PC/controller), D1/D2 (A1/A2 secondaries), D3
(CH-B HV). Energy crosses only via transformer windings; signals only via
isolation amplifiers (HCPL-7520 Opt 060 on D1/D2, AMC1311-class on D3); no
intentional DC paths anywhere. CH-B occupies its own enclosure region with
≥16 mm creepage to every other domain.

## 2. DECISION CH-A (final, rev 2)

**Topology (per channel ×2, A1/A2):** AWG → current-feedback booster
(LM3886 on ±15 V — active through-hole part, hardware mute pin; discrete
fallback NE5532 + TIP122/TIP127 Darlingtons with pre-driver) → Hammond 166N6
filament transformer driven on the **6.3 V full winding**, output on the
**115 V winding** (n = 18.25 — the 166N6 is 115 V single-primary only; there
is no 230 V winding, and half-CT drive giving n≈36 is prohibited) → 2× 47 µF
400 V film DC-block pair (470 kΩ balancing/bleed each; τ = 22 s DC sharing,
zero transient sharing — transient sharing is a FAULT-1 measurement) →
2× 51 Ω 5 W flameproof series resistors (multi-element; one short → 51 Ω
remains) → load.

**Voltage bounds:** rails ±15 V only (prohibits ±18 V): worst rail-short
secondary fault voltage = n × V_rail = 18.25 × 15 = **274 V** (plus
measured leakage-inductance overshoot in FAULT-1) < 400 V DC-block rating.
Available OCV at full drive ≈ 18.25 × 12.5 V = **228 V**; programs use
≤150 V compliance; the 120–150 V window is a program envelope, not the OCV
limit. 100 mA into 750 Ω + 102 Ω = 85 V ✓.

**Core flux (V·s budget):** 166N6 drive-winding budget 23.6 mV·s 0-to-peak;
design limit 17.7 mV·s (0.75×). HONEST ENFORCEMENT STATEMENT: a
script cannot enforce V·s in a current loop — V_pri is set by the load.
The limit holds only while R_load × I_set ≤ 85 V compliance; above it the
booster rails and the core saturates (Tier-2 bounds the result).
Unconditional width cap: t_phase ≤ 17.7 mV·s / 13.4 V = **1.32 ms**.
Compliance-conditional table: 3.8 ms at 4.66 V_pri (85 V compliance), 2.15 ms
at 8.22 V_pri. Hi mode NOT unconditionally safe: 2 ms × 12.5 V = 25 mV·s =
106% of budget — Hi widths above 1.32 ms also require compliance ≤ 85 V.
BENIGN-FAILURE MODEL (replaces rev 2's missing energy model, review note):
core-limited — saturated at 23.6 mV·s from zero flux, then output collapses;
worst FAULT-4 into 500 Ω ≈ 2 × 0.431 V·s / 602 Ω = 1.43 mC, ≈ 0.4 J; FAULT-4
absolute ceiling 0.5 J, tied to CORE-2 measurement. Post-saturation primary
current is supply-and-winding limited (tens of A possible; LM3886 internal
limit only if the chip is healthy) → **per-channel rail fuses (5 A time-lag)
+ SCR latch drops booster rails**. Upgrade path: a
230 V : 12.6 V transformer keeps n = 18.25 (rule is "n never above 18.25",
not "no 230 V winding") and doubles the drive-winding budget to 47.3 mV·s;
output-side V·s is set by the output winding (0.431 V·s) either way. CORE-1
from both remanence states with auto-demag; remanence, L(m) (est. 7.6–15 H
→ 19–35% droop at 852 Ω/3.8 ms, UNVERIFIED), leakage L, interwinding C and
the true turns ratio (est. 15.9–16.6 at 10–15% regulation, nameplate 18.25)
are ALL measured in T-CHAR (new test); Tier-2 is set output-referred from the
measured ratio.

**Sensing (rev 3, A6/A8/A10/A15):** loop shunt 0.33 Ω minimum (keeps
LM3886 input offset — 1 mV typ, 10 mV max — under 30 mA standing primary
current; add offset trim or DC servo, subtract residual from the 17.7 mV·s
budget) + Tier-2's own shunt + secondary 1.2 Ω shunt → HCPL-7520 Opt 060
(VIORM 891 Vpk, D1/D2 ≤274 V fault, OK) → scope. Readback honesty: the
HCPL-7520's 31.5 mV rms output noise ≈ 2.7–3.4 mA rms on 1.2 Ω; **5 mA is
the DETECTION floor; ±5% applies from ≈60 mA per pulse, or below that after
N-pulse averaging (ACC-2 fixes N; note the isolator's 2.7–3.4 mA rms
noise sits close to the 5 mA floor, so single-pulse detection near the floor
is statistical — the controller alarms on P(fault) over a window, not on
one sample; A0 implements the windowed check).** Input clamps + series resistors under
F1/F5. COMPONENT PLACEMENT (A15): one 47 µF + one 51 Ω in EACH output lead
(no lead tied directly to the winding; a primary-secondary breakdown then has
no DC path to the load); note each 470 kΩ balancing resistor is a 128 µA
DC path in the breach case — inside ISO-2's 10 µA only per-terminal total
dominated by design intent, re-measured at ISO-2. Magnetizing-current
droop: state the accuracy envelope as R_total × t ≤ 0.1 × L(m) after T-CHAR
(A6), or pre-compensate the drive waveform.

**Limiters (rev 3, review note):** Tier-1 MCP41010 (3.3 V) tracking 1.6–2×
setpoint on the loop shunt; Tier-2 160 mA output-referred (set from measured
turns ratio) on its OWN second series shunt with its own Kelvin leads and a
bias that makes an open sense lead read OVER-limit (loop shunt short / sense
lead open added to F5) — a single-shunt failure can no longer blind the loop
and both tiers at once. Tier-1 trips clamp the drive within µs (A9 resolved).
Tier-2 → SCR latch: cuts relay coil, pulls the LM3886 mute pin, AND drops
booster rails (with the 5 A rail fuses and 16.5 V crowbar of A13, the 274 V
ceiling holds even from a mis-set bench supply). Discrete fallback (NE5532 +
TIP122/127) has no mute pin: the fallback counts only with a base-drive clamp
or rail cut of its own (A16).

**Output (rev 3, A11):** HV reed class — Standex H-series is Form A/Form B
only (no Form C; Pickering 67/68 has Form C at 5 kV/2.5 kV). Per A channel:
one Form A in series AFTER the caps+resistors, and one Form B ACROSS the
output terminals (shorting contact on the output side only — ahead of the 51 Ω
pair it would dump 23.5 µF at 274 V through 102 Ω, 2.7 A, welding the reed).
De-energized = output open AND output terminals shorted. Breaking capacity: F1 with
mute effective is 274 V × 0.16 A ≈ 44 W ≈ 88% of the H-series 50 W rating;
core-saturation normally precedes relay opening but that is UNPROVEN —
FAULT-4 records the current at contact opening (A12).

**Fault bounds (rev 3 numbers):** booster shorted to rail, mute
ineffective: peak = 274 V / (500+51+51) Ω ≈ **497 mA** (455 mA one 51 Ω
shorted) until relay drop (~15 ms electrical, ≤50 ms worst); the
core-limited model (0.4 J / 1.43 mC ceiling above) bounds what actually
reaches the load before the relay acts. FAULT-1/FAULT-4 ceilings: fail
if >400 V at the DC-block, >0.5 J delivered, or Tier-2 >200 µs late. Mute
effective: ≤160 mA ≤ 50 ms. Sustained DC cannot pass the transformer.

**Open risks:** 166N6 bandwidth >2 kHz and remanence (CORE-1/FREQ-1);
LM3886 in transconductance loop needs gain ≥10 topology and compensation
for open-secondary stability (commissioning); 47 µF/400 V film caps are
large/costly (~$10–20 each); pre-order lookups (LM3886 stock, reed class,
AMC1311 carrier).

## 3. DECISION CH-B (final, rev 2)

**Topology (per unit):** CCFL-inverter-class module + CW doubler → **rail
zener stack clamp 1.65 kV** (≥5 W continuous at 1.85 mA — MOV-class
rejected: 0.6–1 W continuous risks thermal open failure, F15 escalation) →
5× 240 kΩ 2 W flameproof charge chain (hard CC **≤1.85 mA** worst
one-short; rail max 1680 V only with clamps verified) → switched bank
**1.0 / 2.2 / 3.3 nF** positions, **6.5 nF max** (+10% = 7.15 nF) — manual
rotary/jumper selection, de-energized only, never switched live; bank
capacitors 2 kV **MKP film** preferred over ceramic (zero C(V) drift, no
C0G-at-2 kV availability risk) — with bank clamp nominal 1500 V; discharge
switch IXTH02N250 (2500 V, 600 mA pk class) with gate drive sized for the
full discharge (**on-time ≥ 1.5 ms**, edge-triggered one-shot caps gate
time at 2 ms — B16): **fibre-optic trigger (TOSLINK class) into a
D3-battery-powered gate driver with ≥10 V of drive** (the 450 Ω R_DS(on)
figure is at 10 V_GS; a 9 V battery through an LDO is not enough) — the
VOM1271 photovoltaic driver is DISQUALIFIED (B2: 5.3 nC Miller charge over
15 µA typ = 353 µs rise, and VIORM 707 Vpk with 5 mm creepage is not a
D0–D3 barrier); output chain **5× 4.7 kΩ PR02 (2 W, 500 V)** — VR37/VR68
start at 100 kΩ, there is no 4.7 kΩ in those series (B8) — 23.5 kΩ nominal;
one-short → 18.8 kΩ → 84 mA peak, within the invariant; the LAST 4.7 kΩ
element sits at the load end of the lead so lead capacitance
(100 pF at 1575 V = 0.16 µC) discharges through series limit (B12); terminal 10 MΩ always-on bleed + bank 4.8 MΩ
relay-switched bleed (break-before-make); output relay = HV reed class —
**Pickering 68 Form A 200 W version** (lookup-gate decision 2026-11-28:
the B relay load 1500 V x 65 mA = 97.5 W exceeds the 50 W rating of Standex
H and Pickering 67/68 standard parts; the 200 W Form A covers it with the
same architecture; PN/stock verification pending in the pre-build lookup).
G2R-2 remains rejected: 1000 VAC open-contact < 1500 V DC, 125 VDC
switching, 8 mm creepage.

**Bounds (by construction; V_clamp_max 1575 V ASSUMED → measured in
CLAMP-1):** E_store = ½ × 7.15 nF × 1575² = **8.9 mJ** worst-case; I_pk =
1575 / (23.5 k + 0.45 k) = **65.8 mA** nominal (84 mA one-resistor-short);
sustained ≤ 1.85 mA; decay τ = (23.5 k + R_L) × C = **24–245 µs** worst;
rise ≤ 10 µs (gate-drive dependent, UNVERIFIED until measured). REQ-CHB-1:
"output voltage" = open-circuit storage 300–1500 V.

**Rail regulation (rev 3, I1/B3/B5/B6):** the CCFL pump runs FROM THE D3
BATTERY (pump class normally returns lamp current to input ground — no rated
barrier; a battery-fed pump removes the D0–D3 power crossing entirely),
switched by an HV reed (Form A, coil in D0; H-series coil-contact 20 kVDC).
CW doubler diodes ≥3 kV per position (each sees full output; UF4007 is
1000 V — struck, B5); doubler caps rated for unloaded voltage. Rail stack
1.65 kV with **series ballast between doubler and stack** (B3: the stack
carries whatever the pump delivers, not 1.85 mA; CLAMP-2 passes only if
V×I ≤ half the stack rating at 100% duty). Rail-stack-open is a single
silent fault (B6): bank clamp rated for it (rated power added) + periodic
clamp proof test. CLAMP TOLERANCE (B4): ±5% spans 1425–1575 V; REQ-CHB-1
restated "up to the clamp minimum", or the stack is selected at CLAMP-1 to a
measured 1525–1575 V at its actual 125 µA. Divider: **40 MΩ = 8× 5.1 MΩ**
(5 MΩ is not standard — B8); **tap 43 kΩ on 8×5.1 MΩ = 40.8 MΩ top
(→ ≈1.66 V at 1575 V; the earlier "40 MΩ/1.69 V" used the rounded ideal —
BOM values govern)** into the **AMC1311B (2 V FS, offset ±1.5 mV = ±15 V on the bank;
rev 2's 4.0 kΩ tap assumed the HCPL-7520's ±200 mV — wrong isolator, B1)**;
5 V on the bank = 5.4 mV (the pre-energise check works); the AMC1311's
isolation is VIORM/working **2120 Vpk/2120 VDC**, understated in rev 2.
Output is differential around 1.44 V — the LM393 and 74HCT4052 take it via
a differential-to-single-ended stage (specified at design freeze).

**Double fault (switch stuck + relay contacts stuck closed):** ≤1.85 mA DC
sustained — design review output-bound ruling (operator present, sober). **B
hardware average-power bound (F10, design review): 1650² / (4 × 1.2 MΩ) = 0.57 W
at ANY trigger rate** (into a short downstream); stated, no longer only
script-bounded. **B pre-fire check (B13):** trigger inhibited unless the
bank reads within ±5% of setpoint — a stuck pump or open divider otherwise
fires the next pulse at up to 27.6× a 300 V program's energy. **F7 restated
(B15):** the inhibit does not stop bank charging from rail capacitance
(≤1.68 kV); the protection is the relay drop + trigger inhibit; bound
10.1 mJ at the 1680 V rail max (not 9.7 at 1650), F10 average 303 mW.

**Dosimetry (rev 3, B9/B10/B17):** per-pulse charge primary — shunt
integral over the WHOLE gate window (the 1.2 MΩ chain feeds 1.35 mA
throughout: ~2.0 µC per 1.5 ms gate, 18% of the largest pulse; the 230 µs
subtraction was insufficient) or gate shortened to ~6τ of the selected bank;
net DC restated ≈338 µA at 30 Hz from the 6.5 nF bank (411 µA was the old
7.9 nF figure) + ~60 µA tail. Off-state switch leakage (up to 5 µA at
25 °C, 500 µA at 125 °C) is in the DC accounting with a test (B10). Bank
selection: jumpers + identified at program start from its charge time constant
(1.2/2.6/4.0/7.8 ms — B17), never switched live. Readback on D3: divider →
AMC1311B; shunt channel on D3: **20 Ω shunt (84 mA → 1.68 V)** on a second
AMC1311B (B18 — two D3 isolators, not one); the AMC1311's −2.6 V
differential output when its high-side supply is missing doubles as the
dead-battery signal (B14). D3 electronics all run from the D3 battery.

**Open risks:** CCFL module availability/isolation class; IXTH02N250 stock;
AMC1311 carrier availability; clamp stack tolerance (CLAMP-1); battery
service procedure.

## 4. DECISION ISO (final, rev 2)

**Architecture:** four domains as §1. Barrier components and working
voltages: D0–D1/D2 ≤ 274 V fault (166N6 basic 2 kVrms hipot mains
insulation; HCPL-7520 Opt 060 VIORM 891 Vpk ✓; A-channel sense DC-DC =
medical 2×MOPP class ≥500 Vpk continuous — RECOM REM/MGJ2 class, verified
at design freeze, or battery); D0–D3 = 1500 V DC working (AMC1311 VIORM
1500 Vpk; battery for D3 sense; HV reed ≥5 kV coil-contact; CCFL and
gate-drive transformer ratings = design-freeze checklist).

**Channel-count reconciliation (spec fix):** three output connectors
A1/A2/B; "two-channel" = two subsystems.

**Creepage/clearance (IEC 60664-1, uncoated FR-4, PD2, re-based):** D3 is
housed in its own enclosure region with **≥16 mm** creepage to D0/D1/D2
(basic at 1500 V DC; reinforced = physical separation ≥25 mm air, achieved
by enclosure partition) — the old 10 mm failed even basic; D0–D1/D2
**≥10 mm** (reinforced at ≤300 V working). Slots credited to creepage
only; populated first-article measurement incl. connector pins, relay
poles, board underside. Exact table values verified at design freeze.

**Tests (rev 3 labels corrected, I2):** ISO-1A D0–D3 **4 kVrms 1 min —
above 1 MOPP (3.06 kVrms) at 1500 V working; 2 MOPP (7.12 kVrms) is NOT
claimed** (rev 2's "2×MOPP" label was the 212–354 V row value); D0–D1/D2
1.5 kVrms = 1 MOPP at that row (166N6-class limited; medical-grade
transformer remains the upgrade path). ISO-2 per-terminal leakage <10 µA DC,
<100 µA 60 Hz, <400 µA 4 kHz — **assumed 100 pF interwinding may be 300 pF
on layer-wound filament parts (1.13 mA at 4 kHz!) — T-CHAR measures
interwinding C before ISO-2 passes (I6)**. ISO-3 (D1↔D2), ISO-4
(D1/D2↔D3), ISO-5 per-barrier injection at worst-case program + the Program-9
case (D3 pulse stepping D1/D2 barriers through body capacitance, I7) +
**mains-to-D0 as a fifth barrier (I3: ±15 V supply is mains-powered with no
safety class — require certified-reinforced supply, protective earthing of
D0, or battery; the PC may be on a charger)**. Laptop on battery at
runtime. **Part creepage honesty (I4):** AMC1311 8.5 mm, HCPL-7520 8.0 mm,
REM1 8 mm — acceptable as BASIC insulation on their own moulding (material
group I), and the 16 mm/10 mm board rules remain for traces; a ≥15 mm slot
UNDER an 8.5 mm package is impossible — slots are pad-gap only at parts.
Reinforced creepage where demanded = 2× basic, achieved by enclosure
partition, not by the DIP package. **Two-pole output isolation (I5):** each
output needs its second Form A so a barrier breach doesn't leave the other
lead energized.

**Open risks:** CCFL/gate-transformer continuous working ratings; medical
DC-DC class availability; exact 60664-1 table values at freeze.

## 5. DECISION CTRL (final rev 2; provisional pending commissioning)

**Platform:** Windows host, WaveForms SDK (dwf-python) on AD2;
low-voltage emulator commissions everything first.

**Resources:** AWG1/AWG2 = A1/A2 drive; B strictly DIO-triggered; both scope
channels behind **74HCT4052** (TTL VIH 2.0 V ✓ with 3.3 V AD2 DIO at 5 V
VDD; CD4052B rejected — VIH 3.5 V at 5 V) fixed pairs (A1shunt,A2shunt) /
(Bdiv,Bshunt). Observation rule unchanged: fire-only-when-observable; every
fired pulse observed in-limit or faulted; expected-vs-captured comparison;
stale/empty records fail; mux health verified by periodic signature read
(known baseline per pair) against stuck-mux faults (F19).

**DIO (12/16):** heartbeat 1, relay-inhibit 1, 2× MCP41010 SPI at 3.3 V (4),
pump enable/PWM 1, B trigger 1, mux address 2, **panic-sense input 1**
(footswitch state → host halts AWG/pump), **SCR-latch status read 1**. Hi-Z
at open/unpowered → board pulls: relays off, pump low, trigger low, mux =
A pair. USB reconnect: zero state, no auto-resume, fresh arm.

**Heartbeat (C3):** host-written only on completion of each valid control
cycle — the line TOGGLES each cycle, so the retrigger period is 2 cycles vs
the 150 ms timeout: cycle target restated 50 ms with watchdog 150 ms = 1.5×
margin on Windows, measured at commissioning. 555 watchdog: AC-coupled
edge-triggered missing-pulse detector — both stuck-HIGH and stuck-LOW DIO
cause timeout; forced-trip check before each session (the required missing-fault check).
**AD2 memory honesty (C4):** the 2×16k scope config leaves ~1k per generator
and no digital-instrument memory — the config and generator mode (run/wait/
repeat) are named at design freeze; record mode (~1 MS/s) with lost-sample
checks covers A-mode observation (C5), or bursts are gated to acquisitions;
B at 30 Hz sequencing inside 33 ms is MEASURED, not asserted (C6). Demag
(C7, reconciled with S2): decaying AC through the EXISTING current loop
(0.5 A at 50 Hz needs ≈7.4 V at 47 mH est.) with relays inhibited — no
feedback-mode switch; S2's "open-loop voltage-mode" wording is superseded
by this (the drive is the normal AWG path, observed only through the
inhibited-output telemetry). Host
amplitude faults (C8): the only hardware ceiling is Tier-2 160 mA + the 63 mA
fuse; operator analog level-limit ahead of the booster recorded as an option.

**Latency (two-tier, honest):** electrical over-limit ≤50 ms end-to-end;
host-hang/USB-loss ≤ **~250 ms** worst (50 cycle + 150 timeout + 15 relay +
tolerance; was ~300+, corrected); all measured at commissioning.

**F7 over-voltage detection moved to hardware:** dedicated **LM393 comparator
on the AMC1311 Bdiv output node** (always connected, upstream of the mux),
set at 1.55 kV → SCR latch + pump inhibit, ≤20 ms regardless of Windows
jitter or mux state (software 5 ms detect in a 50 ms loop was impossible).

**Sequences:** S1 power-up (outputs open/bled; watchdog off until script
start) · S2 program start (open-loop voltage-mode auto-demag at reduced
amplitude — current-feedback into an open-circuited transformer would rail;
Tier-1 threshold written and verified by low-amplitude threshold-crossing
test before arm; bank <5 V verified BEFORE relay energize) · S3 run (pump
gate off ≥100 µs pre-trigger with CW-residual baseline noted; per-pulse µC
primary dosimetry; over-limit → mute + relay) · S4 stop (request/evidence
separated: writes execute unconditionally — pump off, trigger stop, relay
drop; verification post-hoc with alarms) · pre-flight panic-press
coil-drop check. Scope: A-mode 200 kS/s (16 k buffer = 80 ms > 50 ms
cycle ✓); B-mode trigger-armed per pulse, re-arm <33 ms ✓ at 30 Hz.
Mixed-mode programs declare per-output delivered rates and never run A and
B observation windows simultaneously.

## 6. DECISION SAFE (final rev 2; design review dissent in Appendix A; findings incorporated)

**Single-fault table** (load response → hardware bound):

| # | Fault | Load/output behavior | Hardware bound |
|---|-------|---------------------|----------------|
| F1 | A booster short-to-rail | hard transient, peak ≈274 V/(500+51) Ω ≈ 508 mA (mute ineffective, chip faulted) or ≤160 mA (mute effective) until relay (~15 ms elec, ≤50 ms worst) | n×V_rail = 274 V < 400 V cap rating (n locked 18.25, rails ±15 V); DC-block pair; multi-element series R; transformer blocks DC; SCR-latched relay. FAULT-1/4 measure energy/duration with pass/fail ceilings; no regulation assumed during fault |
| F2 | B switch stuck on | single ≤8.9 mJ pulse then ≤1.85 mA until relay | bank empties; 5×240 kΩ CC; relay interrupts ≤2 mA DC only |
| F3 | Relay contacts welded | no output change; **panic still works**: dual-pole footswitch cuts coils AND booster rails/pump supply — energy sources die | LM3886 mute + rail cutoff (A); pump cutoff + bleeds (B); HV reed contacts; pre-flight panic check (coil + output-zero verification); B-RES after session |
| F4 | Isolation barrier breach | D0 surfaces <60 VDC; channel limits hold | ISO-5 matrix (incl. floating-D0 chassis touch case); all D3 barriers ≥1500 V working by part class |
| F5 | Sense shunt open / lead open / isolator failure / LOOP-SHUNT SHORT (rev 3 A4) | shunt-open: drive interrupted; lead-open: over-limit-biased (Tier-2 reads OVER); loop-shunt short: the loop rails but Tier-2's own second shunt + fuses + crowbar bound it to 0.5 J / 1.43 mC core-limited until relay | Tier-2 on its own shunt with fail-over bias; test: short the loop shunt → Tier-2 trip ≤200 µs |
| F6 | DC-block cap shorted (1 or both) | 1-cap: 47 µF still blocks DC, C_eff doubles; both: only per-pulse imbalance passes | per-event net charge ≤160 mA × width — **608 µC** at the script 3.8 ms envelope (720 was the old 4.5 ms figure); hardware-only duration bound = core: **1.43 mC** (2 × 0.431 V·s / 602 Ω); current-only detection CANNOT see a latent 1-cap short — added as an ISO-2/periodic check ambiguity resolved by T-CHAR baseline comparison |
| F7 | Clamp open + PWM stop-fail (double) | ≤20 ms at ≤ E(1.65 kV) = ½×7.15 n×1650² = **9.7 mJ** (energy ∝ V²: +14% over nominal, not +7% — design review) | hardware LM393 OV comparator (>1.55 kV) → SCR latch + pump inhibit, ≤20 ms; zener stack rated 5 W continuous |
| F8 | Lead open/short / mid-pulse reconnect | A reconnect transient: CC loop recovers in µs; ≤274 V OCV across open lead until relay | B-RES after every lead change; dual bleeds; A reconnect bounded by CC loop + Tier-2 |
| F9 | Series-element failure | graceful: A 1-of-2×51 Ω short → 51 Ω remains; B 1-of-5×4.7 kΩ short → 84 mA peak | multi-element chains everywhere incl. divider (8×5 MΩ) |
| F10 | Repeated trigger / duty | within program envelope; A average: **63 mA time-lag output fuse** (heaviest §8 program is Frequency ramp's corner at ≈55 mA rms, 800 Hz/300 µs/80 mA — the earlier "38 mA" understated it; still under the 63 mA fuse) + THERM-1; B hardware bound **0.57 W** at any rate (above) | THERM-1 pass/fail = temperature RISE vs an unpowered area in the same FLIR frame, contact thermistor reference (±5 °C absolute cannot decide 41 °C) |
| F11 | Supply/reference loss | relays drop (de-energized = safe); Tier-2 reference loss raises trip point — UVLO on ±15 V and 12 V rails in watchdog chain | 555 AC-coupled watchdog; UVLO interlocks specified |
| F12 | Inter-output current | per-channel CC bounds on every path; A+B never simultaneous on one region (Program 9 revised to sequential lockout); A1+A2 aggregate ≤200 mA normal into the configured aggregate load network | no inter-domain components |
| F13 | 555 stuck HIGH / driver short | relays held | AC-coupled missing-pulse detector; Tier-2 SCR shunts coil power directly |
| F14 | Host hang, DIO stuck LOW | timeout 150 ms → relays drop | AC coupling (stuck-LOW no longer holds HIGH) |
| F15 | Bdiv divider open / isolator fail / D3 battery dead | software reads 0 V, pump 100% duty → clamp heating; next pulse at full clamp voltage (27.6× a 300 V program) | bank clamp rated for full pump power; pre-fire setpoint check (B13); the comparator shares divider+isolator+battery with software — the INDEPENDENT layers are the two passive clamps + relay (B14); AMC1311 −2.6 V output = dead-battery alarm |
| F16 | Pump MOSFET short ON | clamp heating as F15 | 5 W stack; independent pump-power cutoff on panic/watchdog/OV |
| F17 | A AWG DC offset / input bias | core saturates 2–5 ms, primary 3.5 A, secondary → 0 (invisible to secondary-only sense) | Tier-2 primary shunt catches it (primary includes magnetizing current); booster thermal survival |
| F18 | MCP41010 SPI corruption | Tier-1 disabled silently → Tier-2 160 mA holds | S2 threshold verify before arm; write-only part noted |
| F19 | Mux stuck on one pair | host reads wrong channel | periodic signature read (known baseline); observation rule counts unobserved as fault |
| F20 | Bank-bleed contact/bleed open | redundancy lost silently | terminal 10 MΩ always-on bleed; B-RES after session |
| F21 | Panic pressed with welded contacts | **fixed vs rev 1**: dual-pole footswitch also cuts booster rails + pump power | welded contacts no longer defeat panic; wire-break fail-safe (NC) |

**Series limiting per channel:** A: 2×51 Ω 5 W + booster CC + Tier-1 (1.6–2×)
+ Tier-2 160 mA. B: 5×4.7 kΩ + 5×240 kΩ (1.85 mA) + 6.5 nF bank + rail stack +
bank clamp + hardware OV comparator.

**DC blocking:** A: series film pair 2×47 µF/400 V + balancing. **B: NOT
DC-blocked — monophasic capacitive discharge by design (classical capacitive-discharge), net
DC ≤ ~411 µA at 30 Hz max duty; sustained DC bounded by the 1.85 mA charge
chain and relay** (rev 1's "transformer-coupled by construction" was false —
the transformer is upstream of the rectifier).

**Panic chain (rev 3, C1/C2 — reworked):** a **seal-in master relay**
(armed by a deliberate pushbutton, dropped by ANY of: footswitch,
watchdog, SCR latch, under-voltage) — released panic does NOT restart
(restart needs the pushbutton); the mechanical NC footswitch and the other
drops open the master-relay COIL plus the LM3886 mute line; the master
relay's multiple poles switch the booster rails, the CCFL-pump reed coil
and the output-relay coils (pole count now real — rev 2's "pole 2 in the
±15 V rail and pump supply" was three circuits on one pole); rail bleeders
drain reservoir caps so the rails actually die; loss of EITHER booster rail
alone is a PANIC-1 test case (LM3886 one-rail behavior unspecified). 555
AC-coupled watchdog 150 ms; SCR-latched over-limit. De-energized = safe
state; restart = deliberate.

## 7. Commissioning Test Plan (rev 2 — pass/fail ceilings added)

| Test | Content | Pass/fail |
|------|---------|-----------|
| FAULT-1/1b | A rail-fault injection, all setpoints, incl. stuck-threshold | fail if DC-block >400 V, energy >2× model, Tier-2 >200 µs late |
| FAULT-4 | A booster-output-to-rail short (mute ineffective) | fail if peak >600 mA into 500 Ω, relay >50 ms |
| CORE-1 | A transformer worst-case program, both remanence states, auto-demag | fail if any droop signature >20% mid-pulse |
| CORE-2 | Lo-mode V·s envelope across compliance × width grid | fail if magnetizing-current spike >1.5× model |
| FREQ-1 | droop ≤10% to 2 kHz, -3 dB at 4 kHz; mux Ron/settling | as stated |
| ACC-1 | 100 mA into 750 Ω flat-top, ripple ≤10% | as stated |
| ACC-2 | readback ±5% of reading, 5 mA floor, 20 Hz–4 kHz, 3 loads | as stated |
| THERM-1 | worst-case program on phantom load interface | fail if >41 °C |
| ISO-1A/1B | hipot: D0–D3 4 kVrms; D0–D1/D2 1.5 kVrms | no breakdown |
| ISO-2 | per-terminal leakage <10 µA DC / <100 µA 60 Hz / <400 µA 4 kHz | as stated |
| ISO-3/4/5 | inter-domain; per-barrier fault injection at worst-case program | no D0 >60 V; currents within bounds |
| B-RES | terminals <5 V in 2 s (external meter) + **bank-decay check**: bank reading decays with τ = 34 ms (bleed) / 286 ms (divider only) at every stop — the terminal reading alone cannot see a charged bank behind an open switch/relay (T1/F20) | as stated |
| B-SEQ | stop ordering; relay interrupts ≤2 mA DC only | scope capture |
| B-DBL | B double-fault injection | ≤1.85 mA sustained |
| CLAMP-1 | bank clamp ceiling, temperature/current sweep | fail if >1575 V |
| CLAMP-2 | rail stack under stuck-pump 1.85 mA continuous | fail if >1.65 kV, >5 W |
| E-1 | worst-case pulse into dummy, µC + energy cross-check, CW-residual baseline | within ±10% of model |
| RELAY-1 | HV reed DC interruption 100 cycles at actual voltage/current (274 V / 160 mA A; 1500 V / 65 mA B, transformer in circuit on A) | contact resistance ≤150 mΩ (H-series max NEW) or ≤1.5× initial |
| PANIC-1 | panic press under load incl. welded-contact simulation | output off ≤100 ms; rails/pump dead |
| EMULATOR | full matrix incl. frozen samples, wrong mux address, host stall, USB reconnect with armed waveform, stuck contacts, stuck-LOW AND stuck-HIGH DIO, host-stall time ceiling 250 ms | every case faulted or unobserved |
| T-CHAR (new) | 166N6: open-circuit ratio, winding resistances, L(m), leakage L, interwinding C, remanence, saturation knee | feeds Tier-2 setting, droop envelope, ISO-2 4 kHz, core model |
| TIER2-1 (new) | loop-shunt short injection | Tier-2 trip ≤200 µs |
| UVLO-1 (new) | under-voltage interlocks; loss of each booster rail alone | relay drops |
| COMP-1 (new) | F7 comparator threshold + response ≤20 ms at 1.55 kV | as stated |
| STAB-1 (new) | booster stability into open, short, capacitive loads | no sustained oscillation above readback BW (100 mA at 200 kHz = 5 W invisible to the isolator) |
| RECONN-1 (new) | mid-pulse reconnect transient | ≤379 mA peak, recovery time recorded |
| BATT-1 (new) | D3 battery monitor via AMC1311 −2.6 V signature | alarms before drift |
| CREEP-1 | populated first-article creepage/clearance measurement | ≥§4 table |

## 8. Waveform Library (rev 2)

**Waveform reference map:** parameter ranges represent published TENS/EMS/NMES-class neuromuscular activation thresholds and envelopes, including rheobase/chronaxie relationships and reported perception-threshold ranges. The controller reproduces these waveform shapes and amplitudes into resistive dummy loads for measurement-system calibration and stimulator verification; the map defines reference waveforms for resistive-load emulation and measurement.

**Named programs (10; all parameters inside the rev-2 envelopes: A ≤100 mA,
Hi 20–4000 Hz/50–2000 µs, Lo 1–100 Hz/0.3–3.8 ms compliance-dependent with
V·s ≤17.7 mV·s; B 0.05–30 Hz single-shot allowed (REQ-CHB-2), 0.05–8.9 mJ,
bank ≤6.5 nF):**

| # | Name | Channel | Parameters |
|---|------|---------|-----------|
| 1 | Multiphase AM | A | 30–120 Hz carrier, triphasic (net-zero signed integral over the period), 100–400 µs, 0.5–3 Hz sine AM 30–80%, stereo offset 90° |
| 2 | Low-rate biphasic | **A Lo** | 4–10 Hz, biphasic 500–1000 µs (Lo floor 0.3 ms honored), 20–80 mA, duty <20% |
| 3 | Frequency ramp | A | 20→800 Hz ramp 30–300 s, 100–300 µs, amplitude 10→80% |
| 4 | Gated carrier | A | 80–150 Hz carrier, 4–8 Hz square-gate 20–80%, 100–300 µs |
| 5 | Recovery-phase train | **A Lo** | 2–6 Hz, 800–2000 µs + recovery phase, charge-balanced as lead 0.7·w / main w / recovery 0.3·w with equal amplitude (the only balance that closes; 240 µs recovery at w=800 µs is below the 0.3 ms Lo floor — widths of 1000 µs+ make the recovery legal, enforced by the program config), per-pulse envelope |
| 6 | Low-amplitude verification | A | 20 Hz, 50 µs, **10–20 mA** (below 60 mA, readback is detection-only — ±5% needs averaging; program 6 verifies DETECTION, not ±5%), biphasic; verify readback + panic before intensity ↑ |
| 7 | Dual-channel phase sweep | A1/A2 | 50–150 Hz carrier, phase offset swept 0–360° over 10–60 s; 2:3 ratio variant |
| 8 | Fast / high-energy pulse | B | Fast-rise pulse: 1–3 Hz, **0.78–3.6 mJ** (0.5 mJ needs 559 V, below the 700 V min), V_store 700–1500 V, bank 1.0+2.2 nF, **τ 77–107 µs** (24 kΩ × 3.2 nF). High-energy pulse: 1–3 Hz, 3–**7.3 mJ nominal** (8.9 is the tolerance worst case), bank 6.5 nF, τ 156–218 µs. **CTRL note (A0):** bank identification by charge-τ cannot distinguish 3.2 nF from 3.3 nF within ±15% — the 6.5 nF (2.2+4.7-era) vs 3.2/3.3 nF split is fine, but within-pair value confirmation needs the measured C(V) table at commissioning; controller validates against configured values, not measured ones, until then |
| 9 | Interleaved channel pulses | B+A | **sequential lockout, never simultaneous**: B fires only in B-windows with A relay-open around each strike; Combo: B **≤0.25 Hz** 2–7.3 mJ (1–2 Hz with 1 s lockout leaves no A window), Edge-Tease: B single strikes 0.05–0.5 mJ, 5–15 s irregular; A Multiphase AM in the gaps. **CTRL note (A0):** needs per-output relay control (A relay alone opened) — the DIO budget's single relay-inhibit line is insufficient; spare DIO lines exist, addressed at hardware design freeze. Until then the controller REFUSES program 9 at arm (implemented in ctrl/emulator) |
| 10 | Published low-rate pulse train | A Lo | 1–20 Hz pairs, 1–3.8 ms only where R_load ≤ 1.3 kΩ at 60 mA (compliance-conditional), 10–60 mA, 10 s ramp, 15–30 min, auto-off |

## 9. Build Path & BOM Status (rev 2)

1. **Dummy-load emulator** (LV): controller commissioning (§7 EMULATOR).
2. **Soldered perfboard CH-A core** (never solderless breadboard at 150–274 V
   / 2 A — contact resistance and loose feedback wires invite runaway) +
   **point-to-point CH-B in its own enclosure region**.
3. **One PCBWay through-hole run** for the final CH-A board; CH-B on its own
   PCB if creepage control demands it.

**Part-availability decisions (lookup gate, 2026-11-28):** (1) LM3886TF/NOPB
is BACKORDERED — zero authorized stock at TI/Mouser/TME/Newark; decision:
wait, no substitution. (2) HCPL-7520 Option 060 in DIP is factory-order only
(min 1050) — the -560E SMD gull-wing (same 891 Vpk) on a purpose-made slotted
carrier is the pick; merges with the AMC1311B carrier question (a standard
7.62 mm SOIC adapter would defeat the 8.5 mm DWV creepage). (3) 63 mA fuse
(IEC 60127-2): holds up to 60 min at 94.5 mA — it bounds SUSTAINED
over-current (opens at 160 mA in 1-20 s), not 100 mA continuous; the thermal
gate and program duty limits carry that burden. (4) Budget corrections:
8 reeds ≈ USD 377-575 (not ~200); DC-block caps ≈ USD 105 (47 µF/400 V does
not exist in MKP1848C — the part is MKP1848C65050JP4 50 µF/500 V); ±15 V
reinforced module ≈ USD 73 (REM3, 1.5 W/rail — bottom of band); realistic
total ≈ USD 1,400.

**BOM changes vs rev 2 (rev 3):** AMC1311B ×2 (was ×1
non-B; B grade for ±1.5 mV offset; the tap is 43 kΩ not 4.0 kΩ); HV reeds
now **≥6 + 2** (per A channel: Form A series + Form B short; B: Form A
output + Form B bank bleed; + pump-enable reed + second Form A per output
for two-pole isolation — P1; ~$25 each UNVERIFIED, looks low); output
chain 4.7 kΩ **PR02** (VR37/VR68 have no 4.7 kΩ — B8); charge chain 240 kΩ
PR02/VR37 ≥500 V/element (B7); doubler diodes ≥3 kV positions (was UF4007 —
B5); fibre trigger + D3-battery gate driver ≥10 V (was VOM1271 — B2);
5 A rail fuses ×2 + 16.5 V crowbars ×2 (A5/A13); 63 mA time-lag output
fuses (F10); seal-in master relay, multi-pole (C1/C2); divider 8×5.1 MΩ
(B8); 20 Ω D3 shunt (B18); rail bleeders (C2); battery size upgraded for
D3 (now feeds pump + gate driver + isolators).

**Pre-order lookup items (rev 3):** LM3886, TIP122/127, 74HCT4052, AMC1311B
+ DIP carrier ×2, HV reed Form A/Form B (Standex H / Pickering 67-68; count
≥8, price), Hammond 166N6, zener stack + bank clamp parts (power ratings),
MKP 2 kV bank caps (measured before fitting — a 33 nF part taken for
3.3 nF is 10× the energy), IXTH02N250 (leakage-tested at 1.65 kV), CCFL
module (battery-fed), PR02/VR37 resistor series, 8×5.1 MΩ + 43 kΩ divider,
TOSLINK trigger pair, D3 gate-driver part (≥10 V), fibre/SCR/555/seal-in
relay chain, 5 A / 63 mA fuses, 16.5 V crowbar, ±15 V supply with certified
reinforced isolation (I3), footswitch pole count + DC rating, HCPL-7520
Option 060 (the 891 Vpk variant), loop/Tier-2 shunt values.

---

## Appendix A — Design Review Dissent (round 1, preserved verbatim)

> Final disposition: SAFE unresolved. A
> nominal stored-energy calculation, short duration and resistive dummy-load
> measurements alone do not establish that all output limits are met. The 2.47 J
> figure does not establish release within 20 ms, a peak below 590 mA, or
> the subsequent 0.72 J bound. The latter assumes effective current
> regulation and normal compliance during the very fault under review. A DC
> balancing network does not establish transient voltage sharing or
> between-phase discharge. 720 µC is conditional on independent enforcement
> of both current and duration. A per-event limit without a repetition bound
> does not establish average power. A 500 mW refill bound cannot prove a
> 300 mW ceiling. Per-output limits do not establish aggregate current in a
> shared load path. Relay interruption capability requires a verified DC
> rating at the actual contact voltage and load; current alone is
> insufficient. A low-program barrier test cannot establish the worst
> energized fault. CTRL: separating stop requests from subsequent evidence
> addresses the prior sequencing objection. Unselected channels remain
> unobservable, so unintended events in blind intervals cannot be counted from
> those records. No timing measurements were supplied. Hardware
> performance outside the stated dummy-load test conditions remains unverified.

**design review reconciliation:** every contested figure is a commissioning-verified
target; "non-injurious" withdrawn — load/output acceptance of residual
exposure is the operator's explicit judgment (output-behavior ruling, Option
1). final clarification preserved: 720 µC assumes script-enforced phase
width; hardware-only bound 8 mC. Close-out confirmed: no review work pending.

## Appendix B — Independent review (2026-11-26) — disposition

**Verdicts:** all sections NEEDS-WORK. **Top risks:** (1) D0–D3 barrier
components and relay interruption electrically disqualified (B0505S, G2R-2,
HCPL-7520 on D3, 10 mm creepage, welded-contacts-defeat-panic); (2)
unbounded CH-B rail/energy escalation (unregulated CCFL+CW, 7.9 nF sum,
MOV thermal failure, impossible 5 ms software F7 detect); (3) CH-A
transformer overvoltage (n=36/648 V), Lo-mode core saturation, no mute pin,
undersized discrete fallback, no average-power bound.

**Disposition (all folded into rev 2):** 166N6 spec corrected and n locked
18.25 with ±15 V rails (274 V fault ceiling); LM3886 + Darlingtons; Lo-mode
V·s envelope; readback floor 5 mA + 1.2 Ω shunt + clamps; limiter sense
nodes specified; bank re-valued 1.0/2.2/3.3 nF MKP; divider 40 MΩ/4 kΩ
tap; PV-or-burst gate drive ≥1.5 ms; zener stack 5 W + rail stack; CC bound
rounded to 1.85 mA; B0505S removed (battery); AMC1311 on D3; creepage
re-based (16 mm/partition + 10 mm); ISO-1 split + ISO-2 re-scaled; 74HCT4052
+ 3.3 V MCP41010; hardware OV comparator; 555 AC-coupled 150 ms; host-hang
250 ms; DIO +2 (panic sense, latch status); demag open-loop; scope rates
stated; F1 honest no-regulation case; F7 energy math +14%; F9 multi-element
A; F10 THERM-1 + duty ceiling; F13–F21 added; CH-B DC-block prose corrected;
panic dual-pole; Program 8 physics fixed; Program 9 sequential lockout +
0.05 Hz floor (REQ-CHB-2); triphasic net-zero wording; Programs 2/5
relabeled A Lo; 12 uncovered test claims given covering tests + pass/fail
ceilings; perfboard not solderless breadboard. Remaining UNVERIFIED
numbers carried as the §7 commissioning targets and §9 lookups.
