# Ordering & pricing plan — build bible rev 3

**Status:** Draft 2, 2026-11-27. Supersedes
[ordering-plan.md](ordering-plan.md) (draft 1, rev-2-aligned): re-priced and
re-parted for **rev 3** after the design review. Prices are
budget figures (\~) or single-unit US listings seen 25–27 Nov 2026; all
LOOKUP lines must clear the pre-order gate before ordering. Buy per phase;
every phase ends on dummy loads with a measurable gate (bible §7 rev 3).

**Carried over from draft 1:** phase ladder and gates; MITERS bench-gear and
scrounge rules with their safety gate (free parts pass the same lookup and
commissioning tests as purchased ones; "free" never relaxes ISO gates).
**Changed in rev 3 (the design review):** AMC1311B ×2 at a 43 kΩ tap (was one isolator
sized for the wrong full-scale); HV reed count ≥8 with Form A/B reality
(was 3); fibre trigger + D3-battery gate driver (VOM1271 struck); PR02
resistors where VR37/VR68 do not exist; ≥3 kV doubler diodes (UF4007
struck); 5 A rail fuses + 16.5 V crowbars; 63 mA output fuses; seal-in
master relay; the CCFL pump now runs from the D3 battery (bigger battery);
LM3886 needs ±12 V minimum, not a single 12 V.

---

## Phase A0 — Emulator, bench and dummy loads (≈$45)

| Item | Qty | Source | Est. |
|------|-----|--------|------|
| Solderless breadboard + jumpers (LV emulator only) | 1 | Amazon | \~$12 |
| Resistor assortment 1% (emulator loads) | 1 | Amazon | \~$10 |
| **Dummy-load resistor banks (the Dynaload cannot be the A load)** — non-inductive, ≥300 V rating on A, series strings rated 2 kV for B | sets | DigiKey/Mouser | \~$25 |

Gate: EMULATOR matrix (§7 rev 3) passes; all fault cases faulted or unobserved.

MITERS note: scopes/supplies/FLIR from the free-gear table apply from this
phase on; the Dynaload is for DC soak under 100 V only.

## Phase A1 — Channel A core (≈$155)

| Item | Qty | Source | Est. |
|------|-----|--------|------|
| LM3886 TF **LOOKUP** (active at TI, mute pin 8) | 2 | DigiKey/Mouser | \~$16 |
| TIP122/TIP127 Darlingtons (fallback) | 4 | DigiKey/Mouser | \~$4 |
| NE5532 DIP-8 (driver) | 4 | DigiKey/Mouser | \~$3 |
| 47 µF 400 V film DC-block **LOOKUP** (one per lead per channel) | 4 | DigiKey/Mouser | \~$60 |
| 470 kΩ balancing 1 W | 8 | DigiKey | \~$4 |
| 51 Ω 5 W flameproof (one per lead per channel) | 4 | DigiKey | \~$6 |
| 0.33 Ω loop shunt + Tier-2 second shunt, Kelvin | sets | DigiKey | \~$8 |
| 5 A time-lag rail fuses + holders **LOOKUP** | 2 | DigiKey | \~$8 |
| 16.5 V crowbar (SCR + TL431 class) ×2 | 2 | DigiKey | \~$10 |
| 63 mA time-lag output fuses **LOOKUP** (blow-time curve at 100–160 mA) | 2 | DigiKey | \~$6 |
| Perfboard, sockets, TO-220 heatsinks, hardware | — | Amazon | \~$15 |
| ±12–15 V bench source for the pair (two 12 V packs or MITERS Sorensens ×2) | 1 | owned/MITERS | \~$0–20 |

Gate: 100 mA flat-top into 750 Ω at low voltage; mute path proven; TIER2-1
loop-shunt-short trip ≤200 µs; Tier-1 threshold verify before arm.

Note: LM3886 needs 20 V total minimum — ±12 V packs work. The 47 µF/400 V
film caps remain the budget outlier; the 2×22 µF/450 V option (droop
16.2 → 34.5 V at 100 mA/3.8 ms) is decided at the A3 gate.

## Phase A2 — Channel A full compliance (≈$130)

| Item | Qty | Source | Est. |
|------|-----|--------|------|
| Hammond 166N6 **LOOKUP** (6.3 V CT 4 A / 115 V single primary) | 2 | Mouser | \~$70 |
| ±15 V supply with certified reinforced isolation **LOOKUP** (I3: mains is the 5th barrier) | 1 | DigiKey | \~$35 |
| Passives, TL072/LM393, SCR latch parts | — | DigiKey | \~$25 |

Gate: T-CHAR (measured turns ratio sets the output-referred Tier-2; L(m),
leakage, interwinding C, remanence, saturation knee); CORE-1/CORE-2; FREQ-1
(rise ≤20% of 50 µs phase at 100 mA/750 Ω); FAULT-4 (≤0.5 J ceiling);
STAB-1 (open/short/capacitive loads).

## Phase A3 — Channel A isolation and limiters (≈$95)

| Item | Qty | Source | Est. |
|------|-----|--------|------|
| HCPL-7520 **Option 060** **LOOKUP** (the 891 Vpk variant, not the base part) | 2 | DigiKey | \~$30 |
| Medical 2×MOPP DC-DC 5 V (RECOM REM class) **LOOKUP** | 2 | DigiKey | \~$30 |
| MCP41010 (3.3 V), 74HCT4052, LM393, latch chain | — | DigiKey | \~$20 |
| Rail bleeders, sense-protection clamps | — | DigiKey | \~$15 |

Gate: ACC-2 (5 mA detection floor; ±5% from ≈60 mA or N-pulse average);
ISO-2 per-terminal leakage (DC/60 Hz/4 kHz — interwinding C measured first);
Tier-2 independence (digipot fault injected, Tier-2 still trips).

## Phase B1 — Channel B rehearsal at low voltage (≈$45)

| Item | Qty | Source | Est. |
|------|-----|--------|------|
| Stand-in MOSFET (IRF830 class) | 2 | DigiKey | \~$5 |
| MKP 2 kV bank caps 1.0/2.2/3.3 nF **LOOKUP** (measured before fitting) | 3 | Mouser | \~$12 |
| 4.7 kΩ PR02 output chain sets (last element at the electrode end) | 10 | DigiKey | \~$8 |
| Gate-drive rehearsal: TOSLINK pair + driver parts | 1 set | DigiKey | \~$15 |
| 240 kΩ PR02/VR37 charge chain ≥500 V/element **LOOKUP** | 10 | DigiKey | \~$12 |

Gate: trigger timing; µC dosimetry vs shunt integral over the whole gate
window; bank identification from charge τ (1.2/2.6/4.0/7.8 ms); observation
rule at 30 Hz (measured, not asserted).

## Phase B2 — Channel B at full voltage (≈$430)

| Item | Qty | Source | Est. |
|------|-----|--------|------|
| CCFL inverter module **LOOKUP** (battery-fed; isolation now non-critical since D3-powered) | 1 | surplus/DigiKey | \~$40 |
| CW doubler: **≥3 kV diode positions** + HV caps | set | DigiKey | \~$25 |
| Zener stack 1.65 kV + bank clamp, rated for full pump power **LOOKUP** + series ballast | sets | DigiKey | \~$55 |
| IXTH02N250 **LOOKUP** (leakage-test at 1.65 kV before use) | 2 | Mouser | \~$40 |
| Fibre trigger + D3-battery gate driver ≥10 V **LOOKUP** | 1 set | DigiKey | \~$20 |
| HV reed relays (Standex H Form A/B / Pickering 67-68) **LOOKUP** | 8 | DigiKey | \~$200 |
| 8×5.1 MΩ + 43 kΩ divider, 20 Ω shunt | set | DigiKey | \~$12 |
| AMC1311B + DIP carrier **LOOKUP** ×2 | 2 | DigiKey | \~$25 |
| D3 battery (now pump + gate + isolators) + LDO/boost | 2 | Amazon | \~$20 |
| HV probe (2.5–4 kV) for FAULT/CLAMP tests | 1 | Amazon | \~$50 |

Gate: CLAMP-1/2 (1% DC method, probe loading accounted), E-1 (±10%), B-RES +
bank-decay check, B-DBL ≤1.85 mA, COMP-1 (F7 comparator ≤20 ms), PANIC-1
(incl. welded-contact sim, one-rail loss, no-restart-on-release).

## Phase F — Final assembly and full commissioning (≈$185)

| Item | Qty | Source | Est. |
|------|-----|--------|------|
| Seal-in master relay (multi-pole) + pushbutton chain | 1 set | DigiKey | \~$15 |
| Dual-pole NC footswitch **LOOKUP** (pole count + DC rating) | 1 | Amazon | \~$25 |
| PCBWay: CH-A board (both channels) | 1 | PCBWay | \~$85 |
| PCBWay: CH-B board (own region, ≥16 mm partition) | 1 | PCBWay | \~$45 |
| Enclosure, connectors, wiring | — | Amazon | \~$15 |

Gate: the full §7 rev 3 table; then the operator's explicit acceptance call
before any output connection.

---

## Pre-order lookup gate (all LOOKUP lines; blocks ordering)

1. LM3886 TF stock/price (active, TI).
2. Hammond 166N6 — current hipot, stock; **scrounge rule: single-primary
   filament transformers only, measured OCV ratio ≤18.25** (tube parts with
   plate windings ring up ~600 V idle).
3. HCPL-7520 **Option 060** specifically (891 Vpk VIORM).
4. AMC1311B (B grade) + DIP carrier ×2.
5. IXTH02N250 TO-247 ×2 — leakage-test each at 1.65 kV.
6. HV reed ≥8: Standex H12 (Form A/B) or Pickering 67/68; ≥2.5 kVDC open,
   20 kV coil-contact; price (rev 3 count).
7. Zener stack/bank-clamp parts: power at full pump current, tolerance,
   tempco (+0.1%/K typical).
8. MKP 2 kV 1.0/2.2/3.3 nF — measured values before fitting.
9. CCFL module battery-fed — any PCB-mount 1 kVrms class.
10. Fibre trigger (TOSLINK class) + D3 gate driver ≥10 V.
11. 5 A / 63 mA time-lag fuses — blow-time curves.
12. 16.5 V crowbar parts; ±15 V supply with certified reinforced isolation.
13. 74HCT4052, MCP41010, LM393, NE5532 — confirm at order.
14. Dual-pole NC footswitch — pole count, coil-path DC rating.
15. 0.33 Ω/Tier-2 shunt precision parts; PR02/VR37 series values.

## Budget summary

| Phase | Est. |
|-------|------|
| A0 emulator + dummy loads | \~$45 |
| A1 CH-A core | \~$155 |
| A2 CH-A compliance | \~$130 |
| A3 CH-A isolation | \~$95 |
| B1 CH-B rehearsal | \~$45 |
| B2 CH-B full voltage | \~$430 |
| F final + PCBs + panic chain | \~$185 |
| **Total** | **≈$1,085** |

Rev 3 raised the total from draft 1's ≈$820: the relay count tripled (Form
A/B reality), the second D3 isolator and battery-fed D3 electronics, the
fibre trigger, and the fuses/crowbar/master-relay safety chain are all new
line items the reviews demanded. The largest single line is the 8 HV reeds
(\~$200). Scrounge offsets (if MITERS provides transformers, reeds, bank
caps, CCFL): −$70 −$200 −$12 −$40 → **≈$763**.

## MITERS free-gear table (unchanged caveats)

Applies as in draft 1 with the design review corrections: Rigol scopes (earthed probe
grounds — differential probes or the isolated Yokogawa for cross-domain),
Yokogawa DL708E (module-dependent isolation; D1/D2 fine, never D3),
Sorensens ×2 for split rails (crowbar still required), GEN300-17 static-only
with OV locked, Dynaload DC soak ≤100 V only, FLIR A65 for temperature
RISE with contact-thermistor reference, Metcal rework for the AMC1311B
carriers. Scrounge safety rule unchanged: datasheet-verified ratings, same
commissioning tests, ISO gates never relaxed.
