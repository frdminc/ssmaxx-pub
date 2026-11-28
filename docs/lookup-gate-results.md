# Pre-order lookup gate: results (web distributor pass)

Status: lookup pass 1, 2026-11-27/28. Facts only; nothing ordered.

Scope: the 15 LOOKUP items of the "Pre-order lookup gate" in
[ordering-pricing-plan.md](ordering-pricing-plan.md) (draft 2, rev 3), plus the
plan's other LOOKUP lines (A1 47 uF DC-block, A3 medical 5 V DC-DC).

Method: DigiKey, Mouser and Octopart refuse automated fetches (HTTP 403), so
stock and price come from the findchips.com aggregator (authorized rows:
Mouser, Newark, TME, Arrow, TTI, Verical, RS, Master/Onlinecomponents) and
from manufacturer pages and datasheets (TI, Broadcom, ST, Vishay, WIMA,
Littelfuse, Schurter, Standex, Pickering, Hammond, RECOM, Linemaster).
DigiKey stock is therefore UNVERIFIED for every item. Stock figures are a
snapshot; recheck at order time. Broker rows (Win Source, Unikey, Futuretech,
Chip Stock, Quest and similar) are flagged and are not a recommended source.

## Summary

| # | Item | Pick (exact PN) | Authorized stock seen | Unit price at our qty | Verdict |
|---|---|---|---|---|---|
| 1 | LM3886 TF | LM3886TF/NOPB (TO-220-11 isolated) | 0 (TI, Mouser, TME) | $7.59 TI, $9.72 Mouser | BLOCKED on stock: backorder; no broker buys |
| 2 | Hammond 166N6 | 166N6 | Newark 100, Mouser 12 | $18.42 | Buy, or scrounge single-primary only |
| 3 | HCPL-7520 Opt 060 | HCPL-7520-060E (DIP-8) | 0 (Mouser factory order, min 1050; Newark 0) | $6.24 Newark | BLOCKED for DIP; -560E (SMD gull-wing, same 891 Vpk) Mouser 483 at $7.36 |
| 4 | AMC1311B + carrier | AMC1311BDWV (SOIC-8 DWV) | Newark 120 | $10.02 | Buy chip; carrier UNVERIFIED |
| 5 | IXTH02N250 | IXTH02N250 (TO-247) | Mouser 451, Newark 1140 | $21.64 | Buy |
| 6 | HV reeds x8 | Standex H12-1A69 / H12-1B69 | TME 60 (1A); 1B none priced | $50.22 at qty 10 | Buy 1A; Form B source UNVERIFIED; see flag A |
| 7 | Zener clamp | 1N5388B (200 V 5 W) x8 + trim zener | TME 723, Newark 4289 | $0.21-0.43 | Buy |
| 8 | MKP 2 kV 1.0/2.2/3.3 nF | WIMA FKP1U011004D00KSSD / FKP1U012205D00KSSD / FKP1U013305D00KSSD | Mouser 22 / 1529 (alias PN) / 0 | $1.00 / $3.01 / $1.42 | Buy; 3.3 nF on backorder or 1.0+2.2 in parallel |
| 9 | CCFL module | TDK CXA-M10A-L (obsolete) | none authorized | \~$122 broker | Scrounge; output spec UNVERIFIED |
| 10 | Fibre trigger + driver | TOTX1350(F) + TORX1350A(F); UCC27517 or TC4420 | Newark 147 TX; Verical 10 RX | \~$9 + \~$11; $1-2 | Buy spares (both NRND) |
| 11 | Fuses | Littelfuse 0218005.HXP (5 A T); Schurter 0034.3105 (63 mA T) | Mouser 29903; Mouser 669 | $1.36; $2.33 | Buy; see flag B |
| 12 | Crowbar; +/-15 V reinforced | TYN612RG + TL431ACLP; RECOM REM3-1215D/C | Mouser 2632 + 2989; Mouser 4 | $1.51 + $0.89; $72.54 | Buy; see flag C |
| 13 | Jellybean ICs | CD74HCT4052E, MCP41010-I/P, LM393P, NE5532P, TL072CP | all stocked | $0.53-2.04 | Buy |
| 14 | Dual-pole NC footswitch | none confirmed (Linemaster 532-SWH is AC-rated only) | - | $170 Linemaster direct | UNVERIFIED: no part with a DC rating found |
| 15 | Shunts, PR02/VR37 | WSL2512R3300FEA; PR02 4.7k/240k; VR37 5.1M | Mouser 58444; 17016 / 9419; 0 | $0.68; $0.41; $0.79 | Buy; 1.2/20 ohm shunts and 43k 0.1% UNVERIFIED |
| A1 | 47 uF 400 V film | Vishay MKP1848C65050JP4 (50 uF 500 V; no 47 uF in series) | Mouser 153 | $26.32 | Buy; about $105 for 4, not \~$60 |
| A3 | Medical 5 V DC-DC | RECOM REM1-0505S (unreg.) or REM3-0505S/A (reg.) | Mouser 1698; TME 24 | $18.99; $59.62 | Buy |

## Flags for the design record

These are facts from datasheets that bear on frozen design figures. No
design change is made here; they go to the next review round.

- Flag A (reeds, item 6): Standex H and Pickering 67/68 Form A are rated
  50 W maximum switching (any V x A). The bible's RELAY-1 loads are
  274 V x 160 mA = 43.8 W (inside) and 1500 V x 65 mA = 97.5 W (outside the
  50 W rating). Parts that cover 97.5 W on paper: Pickering 68 Form A 200 W
  version, Pickering 67/68 Form C 100 W version, Coto 9105 (100 W); exact
  PNs and stock UNVERIFIED. Form B: Standex H12-1B69 and H24-1B69 exist
  (confirmed); Pickering 67/68 has no Form B. Pickering 67/68 Form C at
  5 kV standoff / 2.5 kV switching is confirmed. The 8-reed cost is about
  $377-402 (Standex at TME) or about $575 (Pickering), against the plan's \~$200.
- Flag B (63 mA output fuse, item 11): IEC 60127-2 time-lag limits say a
  63 mA fuse must NOT open within 60 min at 1.5x (94.5 mA). At 100 mA
  (1.59x) it may hold for tens of minutes or longer, so it does not
  protect at 100 mA on a useful timescale. At 160 mA (2.54x) expect about
  1-20 s (bounded by the 2.1x and 2.75x limits, curve not read). It passes
  38 mA rms (0.6x) continuously. The fuse is rated 250 VAC with no DC
  rating, and its cold resistance is about 14 ohm. Also, the gate's Schurter
  0034.3110 is the 200 mA part; the 63 mA FST is 0034.3105.
- Flag C (+/-15 V reinforced, item 12): REM3-1215D gives +/-100 mA
  (1.5 W per rail, 3 W total), 250 VAC working, 2xMOPP, 5 kVAC test.
  That is the bottom of the plan's 1-3 W per rail band; no in-stock
  reinforced +/-15 V module above 1.5 W per rail was found.
- Flag D (HCPL-7520, item 3): the only in-stock Option 060 part is the
  gull-wing SMD -560E (tape and reel) at Mouser. The DIP -060E is factory
  order only. The -000E (no option) is in stock in DIP but carries no
  V(IORM) 891 Vpk rating.
- Flag E (AMC1311B carrier, item 4): a standard SOIC-8 to DIP-8 adapter
  puts DIP rows 7.62 mm apart, below the DWV package's 8.5 mm creepage, so
  it would defeat reinforced creepage. It needs a purpose-made carrier
  (slotted, rows at least 8.5 mm apart) or a 0.6 in row header.
- Flag F (LM3886, item 1): no authorized stock of either LM3886TF/NOPB or
  LM3886T/NOPB at TI, Mouser, TME or Newark. "LM3886TF-NG" is not a current
  TI orderable part number; the TF orderables are LM3886TF/NOPB and
  LM3886TF/NOPB.B (same part, lot-trace suffix).
- Flag G (VR37, item 15): VR37 is 0.5 W / 3.5 kV, range 100 kohm-33 Mohm;
  VR68 is 1 W / 10 kV, 100 kohm-68 Mohm. Neither covers 4.7 kohm or 43 kohm
  (use PR02 or thin film). PR02 4.7k/240k exist; PR02 max working voltage
  500 V is from an RS listing, UNVERIFIED against the Vishay datasheet.
- Flag H (budget): items found dearer than the plan: reeds (above), the
  DC-block caps (about $105 vs \~$60), the +/-15 V module (about $73 vs
  \~$35), medical 5 V DC-DC if REM3 (about $120 vs \~$30; REM1 about $38).

## Per-item detail

The sections below keep the gate numbering. Each lists sources.

### 1. LM3886 TF (TI, isolated TO-220-11, mute pin 8), qty 2

| Item | Finding |
|---|---|
| TF OPNs that exist (TI datasheet SNAS091 Rev C, orderable table) | LM3886TF/NOPB and LM3886TF/NOPB.B only (both ACTIVE, TO-220 NDA, 11 pins, "Staggered Lead Isolated Package", RoHS Exempt). "LM3886TF-NG" does NOT appear in the datasheet or on any distributor listing (it is an old National "-NG" style suffix, not a current TI OPN). ".B" is the same part with TI's newer lot-trace suffix. |
| Non-isolated fallback | LM3886T/NOPB and LM3886T/NOPB.B: ACTIVE, TO-220 NDJ 11 pins; TI $7.969 @1-99, out of stock at TI (2026-11-27). Mute is pin 8 on both. |
| TI direct | LM3886TF/NOPB: ACTIVE, out of stock at TI, $7.59 @1-99 (given by caller). LM3886T/NOPB: out of stock at TI. |
| Mouser | LM3886TF/NOPB stock 0, $9.72 @1 / $7.57 @10 (via findchips, 2026-11-27). Mouser lead time UNVERIFIED: mouser.com blocks automated fetch (403). |
| TME | LM3886TF/NOPB stock 0 ($6.50 @1, $5.41 @10); LM3886T/NOPB stock 0 ($7.04 @1). |
| Newark | LM3886T/NOPB stock 0; no LM3886TF row on findchips for Newark/Farnell. newark.com blocked (403) so direct lead time UNVERIFIED. |
| Arrow / Rochester / Digi-Key | No LM3886TF or LM3886T row appeared on findchips for Arrow, Rochester, Digi-Key, Avnet. Digi-Key and Rochester pages not fetchable here: UNVERIFIED whether they hold stock. |
| Brokers (counterfeit risk, NOT authorized) | Win Source LM3886TF/NOPB 1190 @ \~$11.9-17.9; Unikey 9604 @ \~$11.4 (30+); Futuretech 300 @ $3.50 (price implausibly low, flag); Chip Stock 35140; Shengyu (Hongxing/Honest Han relabel) 6828. |

Recommendation: no authorized stock anywhere found. Buy route in order: (1) backorder LM3886TF/NOPB at Mouser (factory lead time UNVERIFIED, check on the Mouser page before ordering) or TI store; (2) as fallback buy LM3886T/NOPB (non-isolated, also 0 authorized stock) plus a mica/silpad insulating kit; (3) do not buy from brokers for an audio power part that is counterfeit-prone (LM3886 clones are widely reported).

Sources: https://www.ti.com/lit/ds/symlink/lm3886.pdf ; https://www.ti.com/product/LM3886/part-details/LM3886T/NOPB ; https://www.ti.com/product/LM3886/part-details/LM3886TF/NOPB ; https://www.findchips.com/search/LM3886TF ; https://www.findchips.com/search/LM3886T

### 2. Hammond 166N6 filament transformer (qty 2)

| Item | Fact |
| --- | --- |
| Mfr PN | Hammond 166N6 (series 166 "Economical Single Primary", open style) |
| Primary | 115 V 60 Hz, SINGLE primary only (no 230 V tap; the 117/234 V and dual-secondary family is the separate 266 series) |
| Secondary | 6.3 V RMS center-tapped, 4 A (25.2 VA) |
| Hipot | 2,000 V RMS (series datasheet and 166N6 drawing) |
| Insulation / approvals | Class B (130 C) insulation, UL listed as Class A (105 C) design; datasheet lists UL listed and CSA certified (166N6 drawing sheet lists CSA only) |
| Construction | Dual bobbin, no electrostatic shield; open style channel bracket, two-hole chassis mount; min 6 in leads (BLK, GRN pri; GRN, GRN/YEL secondary incl. CT) |
| Dimensions / mounting | A 3.25 in (82.6 mm) x B 1.75 in (44.5 mm) x C 2.00 in (50.8 mm); hole-to-hole 2.81 in (71.4 mm); mounting hole 0.19 in (4.7 mm), Mounting Ref C; 1.12 lb (0.51 kg) |
| List/distributor price | Mouser 546-166N6 $18.42 @1, $15.96 @10; Newark 92F1310 $18.59 @1, $17.93 @5, $17.27 @10; RS/Allied 70181255 $18.42 @1; Onlinecomponents/Master (factory-stock only) $16.44 @1, $14.95 @5; Powell $12.39 @1 |
| Stock 2026-11-27 (findchips) | Newark 100; Mouser 12 (166N6-BULK, 546-166N6 bulk pack: 0); RS/Allied 0; Powell 1; Onlinecomponents and Master show "1 Factory" lead only; Digi-Key not shown by findchips: UNVERIFIED (Digi-Key is 403-blocked) |
| Qty 2 cost | about $37 (2 x $18.42 Mouser) |

Hammond's own page shows no list price (distributor only; links to Trusted Parts). Hammond page does not state a "single primary only" line for the 166N6 itself, but the series name is "Economical Single Primary" and the schematic shows one primary (Blk / Grn) and one center-tapped secondary.

Scrounge rule: scrounged filament transformers are acceptable only if single-primary (one 115 V winding, no 115/230 series-parallel dual primary). A dual-primary unit strapped for 115 V has two windings and a different insulation system; reject. Hipot check target: 2 kV RMS equivalent rating on the label or datasheet; unlabeled units get no credit.

Sources: https://www.hammfg.com/part/166N6 ; https://www.hammfg.com/electronics/transformers/power/166.pdf ; https://www.hammfg.com/files/parts/pdf/166N6.pdf ; https://www.findchips.com/search/166N6

### 3. HCPL-7520 Option 060 (Broadcom), qty 2

| Item | Finding |
|---|---|
| Ordering suffixes (Avago/Broadcom datasheet AV02-0956EN) | HCPL-7520-000E (no option, DIP-8 300 mil, 50/tube); -300E (gull wing, tube); -500E (gull wing, tape and reel 1000); **-060E (DIP-8 300 mil, IEC option, 50/tube)**; -360E (gull wing + 060, 50/tube); -560E (gull wing + 060, tape and reel 1000). "E" = RoHS compliant. |
| Option 060 meaning | IEC/EN/DIN EN 60747-5-2 approval (this 2008 datasheet revision says -5-2; the later -5-5 name is the same option; UNVERIFIED which standard revision current Broadcom text cites). V(IORM) = 891 Vpeak, V(PR) 1670 Vpeak (method b), V(IOTM) 6000 Vpeak; clearance 7.4 mm, creepage 8.0 mm; UL1577 3750 Vrms. Without option 060 the V(IORM) table does not apply (060 only). |
| Package | -060E = standard 300 mil DIP-8 through-hole (as the TF/DIP socket needs). -360E/-560E = gull wing SMD. |
| Key electrical (same for all suffixes) | V(DD1)=V(DD2) 4.5-5.5 V; input +/-200 mV linear; gain V(REF)/0.512 +/-5%; V(OS) +/-6 mV max (typ -0.6 mV); 100 kHz BW; V(REF) 4.0 V to V(DD2). |
| Stock/price, authorized, 2026-11-27 | HCPL-7520-060E: Mouser stock 0 (min 1050 @ $3.62, factory order), Newark stock 0 ($6.24 @1, $5.49 @10). HCPL-7520-360E: Mouser 0; Verical 550 (min qty 201, \~$3.49). HCPL-7520-560E: Mouser 483 ($7.36 @1, $5.48 @10, $4.27 @100), TME 0 ($2.99 @1000). HCPL-7520-000E (no option): Mouser 1038 ($5.42 @1), TME 431 ($4.19 @1), Newark 910 ($4.61 @1). |
| Brokers | Futuretech lists -060E and -060 stock 6000 @ \~$1.5-1.8 (implausibly cheap; flag as unverified/counterfeit risk). |

Recommendation: no authorized DIP-8 -060E stock at qty 2. Options: (a) HCPL-7520-560E from Mouser (483 in stock, \~$7.36 each, gull-wing DIP-8 footprint, V(IORM) 891) if the PCB can take a gull-wing 8-pin SMD footprint; (b) -000E from Mouser/TME/Newark (in stock, DIP-8, but NO V(IORM) rating, so no 891 Vpk claim); (c) back-order -060E (Newark/Mouser factory order, min 1050 at Mouser).

Sources: https://www.mouser.com/datasheet/2/678/V02-0956EN-1143793.pdf ; https://www.findchips.com/search/HCPL-7520

### 4. AMC1311B (TI), qty 2, plus DWV carrier

| Item | Finding |
|---|---|
| OPNs (TI datasheet SBAS786C, package addendum dated 6-Feb-2026) | AMC1311BDWV (tube 64), AMC1311BDWVR (tape and reel 1000), AMC1311BDWVRG4 (tape and reel 1000): all Active, Production, SOIC DWV 8 pin, marking 1311B, -55 to 125 C, MSL 3. The ".A" lines are TI lot-trace variants of the same parts. |
| Package | 8-pin wide-body SOIC (DWV), body 5.85 mm x 7.50 mm nominal; pitch 1.27 mm. External clearance and creepage both >= 8.5 mm (CLR/CPG). |
| Insulation (VDE 0884-17 / DIN EN IEC 60747-17) | V(IORM) 2120 Vpk; V(IOWM) 1500 Vrms / 2120 Vdc; V(IOTM) 7000 Vpk (qualification), 8400 Vpk 1 s production test; V(IMP) 9800 Vpk; V(IOSM) 12800 Vpk; UL1577 5000 Vrms 60 s; CTI >= 600 V, material group I, pollution degree 2. |
| B-grade specs | Input offset V(OS) +/-1.5 mV max at 25 C, V(DD1) 4.5-5.5 V; +/-2.5 mV max for 3.0 V <= V(DD1) <= 5.5 V over temperature; offset drift +/-3 uV/C typ, +/-10 uV/C max; gain error +/-0.2% max; gain drift +/-40 ppm/C max; CMTI 100 kV/us min; T(A) -55 to 125 C; V(DD1) 3.0-5.5 V (non-B part: 4.5-5.5 V, +/-9.9 mV offset). Specified linear input -0.1 V to 2 V; clipping at 2.5 V min; input resistance 1 GOhm; differential output OUTP/OUTN, nominal gain 1 V/V; V(DD2) 3.0-5.5 V. |
| Stock/price 2026-11-27 | Newark AMC1311BDWV: 120 in stock, $10.02 @1, $7.81 @10, $7.70 @25 (listing says "Available until stocks are exhausted"). Mouser AMC1311BDWV 0 ($10.05 @1); Mouser AMC1311BDWVR 0 ($5.30 @1, $4.04 @10, $3.73 @25, $2.98 @1000); TME AMC1311BDWVR 0 (min 1000 @ $3.54). TI direct stock/price: UNVERIFIED (ti.com part-details URL returned 404 for AMC1311B/AMC1311BDWV; exact TI store URL not found). Brokers: Futuretech AMC1311BDWV 100 @ \~$5.07; Futuretech BDWVR 3000 @ \~$1.53 (flag implausible). |
| DIP adapter | UNVERIFIED: no off-the-shelf part found. Search tools returned nothing useful and proto-advantage.com / digikey / mouser block automated fetch. Technical constraint: a standard SOIC-8 to DIP-8 adapter has DIP rows 7.62 mm (0.3 in) apart, which is below the 8.5 mm creepage of the DWV package, so a standard adapter would defeat the reinforced-insulation creepage. Needs a purpose-made carrier with pad rows at the package pitch (about 9.4 mm centres) and a slot, or a wider-row header (0.6 in = 15.24 mm). |

Recommendation: buy 2 x AMC1311BDWV from Newark (120 in stock, \~$10 each at qty 2; listing says "Available until stocks are exhausted") plus a custom carrier; if an adapter is purchased, verify its pin-row to pin-row air gap >= 8.5 mm.

Sources: https://www.ti.com/lit/ds/symlink/amc1311.pdf ; https://www.findchips.com/search/AMC1311B

### 5. IXTH02N250 (IXYS/Littelfuse), qty 2

| Item | Finding |
|---|---|
| Status | Exists, in distribution as IXTH02N250 (Littelfuse-branded, formerly IXYS), TO-247 (TO-247AD, 3 pin), 2500 V, 0.2 A, 83 W; TME describes 1.5 us (switch time), 450 Ohm class (Future: "2500V 200mA 450 Ohm N-ch"). Newark description: "Mosfet, 0.2A, 2.5Kv, 83W, TO-247-3". Lifecycle status: UNVERIFIED (no manufacturer product page fetched; findchips shows active distribution at several authorized sellers). |
| Stock/price 2026-11-27 (authorized) | Newark 900 + 240 (two listings): $21.96 @1, $17.43 @10, $12.89 @100. Mouser 451: $21.64 @1, $13.90 @10. Onlinecomponents.com / Master Electronics 250: $12.55 @5, $12.29 @30 (min 5). TTI (America) min 30 @ \~$12.47. Arrow $21.34 @1 (stock Asia). Verical several lots: $21.47 @1 (stock Americas). TME 0 (min 300 @ $12.12). RS 0. |
| Ratings (IXYS DS100187C 04/12, text via alldatasheet) | V(DSS) 2500 V; V(DGR) 2500 V; V(GSS) +/-20 V; I(D25) 200 mA (T(C) 25 C); I(DM) 600 mA (T(C) 25 C, pulse width limited by T(JM)); P(D) 83 W; BV(DSS) 2500 V min at 250 uA; V(GS(th)) 2.5-4.5 V; I(GSS) +/-100 nA; R(DS(on)) 450 Ohm max (V(GS) 10 V, I(D) 50 mA); "fast intrinsic diode"; TO-247. |
| I(DSS) | 5 uA max at V(DS) = 0.8 x V(DSS) (that is 2000 V, NOT at the full 2500 V), 500 uA max at T(J) 125 C. The datasheet gives no I(DSS) at rated 2500 V: UNVERIFIED for that condition. |
| Alternatives, same family | The same datasheet covers IXTA02N250 (TO-263) and IXTV02N250S (PLUS220SMD). Findchips also lists IXTA02N250HV and IXTH02N450HV (4500 V relative). IXTT02N250 / IXTF02N250 did not appear. Their stock was not checked. |

Recommendation: buy 2 x IXTH02N250 from Newark or Mouser at \~$21.6-22 each ($43-44 for 2); the 5-pc Master/Onlinecomponents price (\~$12.55 each, min 5) is cheaper per part if 5 pieces are acceptable.

Sources: https://www.alldatasheet.com/datasheet-pdf/pdf/528630/IXYS/IXTH02N250.html ; https://www.findchips.com/search/IXTH02N250 ; https://www.findchips.com/detail/IXTH02N250/IXYS-Corporation

### 6. HV reed relays (qty >= 8)

Load check (arithmetic from the stated loads): 274 V x 160 mA = 43.8 W; 1500 V x 65 mA = 97.5 W. The Standex H series and the Pickering 67/68 Form A 50 W versions are rated 50 W max (any DC V x A combination), so the 1500 V / 65 mA load (97.5 W) EXCEEDS their rating. Parts that cover both loads on power: Pickering 68 Form A 200 W version (8 kV standoff / 6 kV switching), Pickering 67/68 Form C 100 W version (2.5 kV switching, 5 kV standoff), Coto 9105 (100 W), Cynergy3 DAT7 (see below, wattage UNVERIFIED).

**A. Standex-Meder H series (manufacturer: Standex Detect / Standex Electronics, datasheet Version 0301 Aug 2025)**

| PN | Form | Coil | Switching (max) | Contact standoff | Coil-to-contact | Coil R / power |
| --- | --- | --- | --- | --- | --- | --- |
| H12-1A69 | 1A SPST-NO | 12 VDC | 10 kVDC, 3 A, 50 W; carry 5 A | breakdown 15 kVDC min "upon request", EN60255-27 | 20 kVDC dielectric min (EN60255-27); 10^12 ohm IR | 230 ohm, 620 mW |
| H12-1B69 | 1B SPST-NC (Form B CONFIRMED exists) | 12 VDC | 10 kVDC, 3 A, 50 W | same as above | 20 kVDC | 180 ohm, 800 mW |
| H24-1A69 | 1A | 24 VDC | 10 kVDC, 3 A, 50 W | same | 20 kVDC | 700 ohm, 822 mW |
| H24-1B69 | 1B | 24 VDC | 10 kVDC, 3 A, 50 W | same | 20 kVDC | 360 ohm |
| H12-1A83 / H12-1B83 / H24-1A83 / H24-1B83 | 1A / 1B | 12 / 24 VDC | 7.5 kVDC, 3 A, 50 W | 15 kVDC (upon request) | 20 kVDC | as above |

- The "H05" coil option is NOT offered: H series coil voltages are 12 and 24 VDC only (datasheet and product page). UNVERIFIED: any 5 V H variant (none listed).
- Mechanics: open-frame, M4 screw mount, 82 x 54 x 21 mm (3.23 x 2.13 x 0.83 in), PCB pins for the coil, switch contacts are flying/axial "sky wiring" leads, operate 3 ms / release 1.5 ms, -20 to 70 C, rhodium contacts, mercury-wet replacement claim. Max 50 W, 3 A, 10 kV (69 switch).
- Prices/stock (findchips, 2026-11-27): TME (authorized): H12-1A69 60 pcs, $56.64 @1, $50.22 @10, $46.39 @20, $42.69 @50; H24-1A69 65 pcs, $53.62 @1, $47.08 @5, $42.85 @10, $38.58 @20, $32.06 @100. Heilind Americas: H12-1A69, H12-1B69, H24-1A69 all 0 stock (listed, no price). Unikey (independent, not authorized) H24-1A69 221 pcs, $93.80 @1 (do not use). H12-1B69 and H24-1B69: no priced listing found (Heilind 0; H24-1B69 not looked up: UNVERIFIED stock/price). Mouser/Digi-Key/Newark: not shown by findchips; direct Mouser/Digi-Key pages 403-blocked, UNVERIFIED.
- Qty 8 cost estimate: 8 x $50.22 = about $402 (H12-1A69 at TME 10-break) or 8 x $47.08 = about $377 (H24-1A69 at TME 5-break). TME ships from EU (freight/duty not included).
- Sources: https://standexdetect.com/products/relays/reed-relays/h ; https://standexdetect.com/wp-content/uploads/sites/2/2025/09/datasheet-reed-relay-series-h.pdf ; https://www.findchips.com/search/H12-1A69 ; https://www.findchips.com/search/H24-1A69 ; https://www.findchips.com/search/H12-1B69

**B. Pickering Series 67 / 68 (PCB SIL / flying-lead)**

Series page (updated 2026-07-23) states verbatim: "1 form A SPST up to 10kV stand-off, 7.5kV switching at 50W (max)"; "1 form A SPST up to 8kV stand-off, 6kV switching at 200W (max)"; "1 form C SPDT up to 5kV stand-off, 2.5kV switching at 100W (max)"; "5, 12 or 24V coils with the option of an internal diode". So the plan's claim of Form C at 5 kV standoff / 2.5 kV switching is CONFIRMED on the manufacturer page. Form B is not offered in 67/68 (Form A and Form C only; Form B exists in Pickering 104, 119, 219, 600, 60/62/63/65).

| PN (catalog table, in stock on pickeringrelay.com, USD) | Form | Switching V / A / W | Standoff | Coil | Stock | Price @1 |
| --- | --- | --- | --- | --- | --- | --- |
| 68-1-A-12/2D | 1A | 7.5 kV / 3 A / 50 W | 10 kV | 12 V, 150 ohm, diode | 6 | $72.20 |
| 68-1-A-12/2 | 1A | 7.5 kV / 3 A / 50 W | 10 kV | 12 V, 150 ohm | 0 | $71.50 |
| 68-1-A-5/2 | 1A | 7.5 kV / 3 A / 50 W | 10 kV | 5 V, 40 ohm | 0 | $71.40 |
| 68-1-A-24/2D | 1A | 7.5 kV / 3 A / 50 W | 10 kV | 24 V, 600 ohm, diode | 0 | $72.40 |
| 68-1-A-5/1D | 1A | 3.5 kV / 3 A / 50 W | 5 kV | 5 V, 40 ohm, diode | 8 | $71.40 |
| 68ES-1-A-12/1D (electrostatic shield) | 1A | 3.5 kV / 3 A / 50 W | 5 kV | 12 V, 100 ohm, diode | 7 | $80.90 |

- Exact Form C PNs, the 200 W Form A PNs, and their stock/price: UNVERIFIED (only table page 1 of 6 was retrievable; datasheet https://www.pickeringrelay.com/pdfs/67-68-high-voltage-reed-relays.pdf returns 403).
- Coil-to-switch isolation for 67/68: UNVERIFIED (not on the page; datasheet 403). Pickering quotes "stand-off" figures, which the series page does not define as coil-to-switch. The Series 600 (up to 20 kV standoff, Form A/B/C, 5/12/24 V coils, customizable, new 2026) is the Pickering alternative for 20 kV but is made-to-order: stock/price UNVERIFIED.
- Qty 8 cost (stock-limited): 8 x \~$72 = about $575; most 68 variants are 0 stock (made to order).
- Sources: https://www.pickeringrelay.com/reed-relays/high-voltage/series-67-68-hv-10w-10kv/ ; https://www.pickeringrelay.com/reed-relays/high-voltage

**C. Cynergy3 DAT7 (Sensata/Cynergy3)**

- DAT72410 (24 V coil, SPST-NO, PCB, 2 A per distributor description): Newark 38K0782 stock 298, $90.41 @1, $81.44 @5, $78.93 @10, $74.98 @25; variants DAT72410F (flying leads, "10KV", Cynergy3 direct 1 in stock, $80.57 @1, $66.27 @10), DAT72410P/S/T/U (panel/PCB/other, mostly 0 stock, \~$65-88 @20).
- Descriptions carry "10KV" (DAT72410F) and "7Kv, 2A" (S/SU/TU/PU/FU variants). Switching V/W, standoff vs switching, and coil-to-contact isolation: UNVERIFIED (Cynergy3 site pages 404 via firecrawl; no datasheet retrieved). Form B/C availability: UNVERIFIED.
- Source: https://www.findchips.com/search/DAT72410

**D. Coto**

- Coto 9105 series (CotoClassic, SMD or through-hole, gold-plated leads, optional diode): "dielectric strength up to 7,000 V", 100 W, vacuum-sealed contacts; distributor stock/price and form UNVERIFIED (datasheet URL from the press release 404s). Coto 5500 / 9000 HV series: UNVERIFIED (not found on cototechnology.com; no spec retrieved). Coto 9105 7 kV does not meet a 20 kV coil-contact figure but meets the 5 kV class.
- Source: https://cototechnology.com/news/new-gold-plated-reed-relay-for-high-voltage-systems/

Recommendation (facts-based): only Standex H series is documented with 20 kVDC coil-to-contact and a Form B (H12-1B69, H24-1B69); it is also the only one with confirmed authorized stock (TME) at qty 8. All 50 W parts fail the 1500 V / 65 mA = 97.5 W load unless that load is a pulse/capacitor-discharge case, which the datasheet does not rate.

### 7. Zener stack / bank clamp, about 1.65 kV DC

Assumption: pump continuous power about 3 W, so clamp current at 1.65 kV is about 3 W / 1650 V = 1.8 mA (worst-case fault current is whatever the ballast resistor allows - sized below).

- Part: onsemi 1N5388B (also 1N5388BG bulk/box, 1N5388BRLG tape-and-reel), 200 V nominal, 5 W axial, case 017AA (Surmetic 40, DO-201AE size: body 8.4-8.9 mm long x 3.3-3.7 mm dia, 1.0 mm lead). Datasheet 1N5333B/D Rev. 19 (July 2024) covers 1N5333B-1N5388B.
- V(Z) tolerance: B suffix = 5 percent: 190 V min / 200 V nom / 210 V max at I(ZT) = 5 mA. Z(ZT) 480 ohm at 5 mA; Z(ZK) 1850 ohm at 1 mA; leakage 0.5 uA at 152 V; I(ZM) max DC 23.6 mA (= 5 W / 210 V); max non-repetitive surge 0.9 A for 8.3 ms; voltage regulation dV(Z) 5.0 V.
- Power rating and derating: 5 W at T(L) = 25 C with 3/8 in lead length; derate 40 mW/C above 25 C; theta(JL) 25 C/W (typical, lead length dependent); max DC junction 150 C (200 C pulsed only). At the assumed 3 W total, each of the series zeners sees only about 200 V x 1.8 mA = 0.36 W, i.e. well under 10 percent of rating - power is NOT the limit in normal operation; the limit is the fault-current cap set by the ballast (keep I(Z) below 23.6 mA per datasheet, ideally under 15 mA).
- Operating-point caveat: at 1.8 mA the zeners run well below the 5 mA test current, so each V(Z) sits below the 200 V nominal (datasheet Fig. 9, V(Z) vs I(Z) for 82-200 V, shows the knee). Measure the string V at the real operating current; do not trust nominal.
- Temperature coefficient: datasheet gives it only as a graph (Fig. 3, range for 10-220 V units, theta(VZ) in mV/C at I(ZT)); the numeric range for 200 V could not be read from the text extraction. UNVERIFIED: exact 200 V value; the plan figure of about +0.1 percent/K (= +200 mV/C per 200 V zener, about +1.6 V/C for an 8-zener string) is consistent with the general rule for high-voltage zeners in this family but not read off the plot. Open the PDF page 4 figure to confirm.
- Count in series for about 1.65 kV: 8 x 1N5388B = 1600 V nominal (1520-1680 V across the 5 percent band at 5 mA; reads somewhat low at 1.8 mA). To land near 1.65 kV use 8 x 1N5388B + 1 x 1N5352B (15 V, 15 V +/-5 percent) = 1615 V, or 8 x 200 V + 1 x 1N5357B (20 V) = 1620 V, or 8 x 200 V + 1 x 1N5361B (27 V) = 1627 V; trimming by measurement is recommended. 9 x 200 V = 1800 V is too high. Buy about 12 x 1N5388B plus a few trim zeners (15-47 V) so the string can be binned/measured.
- Voltage sharing: conducting series zeners share by definition; below breakdown leakage is about 0.5 uA at 152 V, so if symmetric hold-off matters add per-zener equalizing resistors (optional, not checked).
- TVS note: 1.5KE/P6KE are rated 1.5 kW/600 W peak pulse, not continuous dissipation (steady-state dissipation figures are small and datasheet specific; not checked here), so they suit surge clamping, not a continuous-power bank clamp; use the 5 W axial zeners for continuous duty.
- Stock and price (findchips, 2026-11-28; stock from results, price per unit):
  - TME: 1N5388BG onsemi 723 pcs, 1 pc $0.43, 10 $0.342, 100 $0.269. 1N5388B DC Components 359 pcs, 3 $0.483, 10 $0.345, 25 $0.311, 100 $0.221 (ammo pack). 1N5388BRLG 3608 pcs, 10 $0.40, 100 $0.271 (reel).
  - Arrow: 1N5388BG onsemi, 1 $0.21, 10 $0.185, 100 $0.155 (Europe stock); 1N5388BRLG 1 $0.80, 100 $0.317.
  - Newark: 1N5388BRLG 4766, 1N5388BG 4289 / 870, Multicomp 1N5388B 751 (prices not shown in extract).
  - Cost for 12-14 pcs: about $3-5. Recommendation: buy, not scrounge. Verify the string V at operating current on the bench.
- Series ballast resistor class (>= 2 kV, a few W): see item 15(c)/(d) for Vishay VR68 / VR37 / Ohmite Slim-Mox candidates; the ballast must carry the full pump current and drop (V(source) - V(clamp)) at the maximum open-secondary condition, so size R so that I(max) <= about 15 mA; at 3 W, 1.8 mA continuous, dissipation in the ballast is I^2 R, a few W at most for tens of kohm, so a 2-3 W 2-3.5 kV HV resistor (VR68 or Ohmite MOX) is adequate. Final PN and price are in item 15.

Sources: https://www.onsemi.com/pdf/datasheet/1n5333b-d.pdf ; https://www.findchips.com/search/1N5388B

#### Item 7 ballast addendum

Ballast resistor class for the zener stack: VR37 (3.5 kV working, 0.5 W) is rated well above 2 kV but only 0.5 W; at the few-W level the series-ballast option from this lookup is Vishay PR02 (2 W, 500 VDC max: NOT sufficient alone for 2 kV, needs series strings) or several VR37 in series. UNVERIFIED: a single 2 kV, few-W axial part (e.g. Ohmite Slim-Mox); not located.

### 8. MKP/PP film capacitors rated 2 kV DC: 1.0 nF, 2.2 nF, 3.3 nF

Result: ALL THREE values exist as true polypropylene at 2000 VDC in WIMA FKP 1 (PP film, aluminium-foil electrodes plus metallized carrier film, internal series connection; extreme pulse duty, self-healing, tan delta <= 5x10^-4 at 1 kHz; 700 VAC; -55 to +105 C; derate 1.35 percent per K above +85 C for DC; datasheet rev 03.26). The plan's concern that a value might be missing does not apply for this series. FKP 1 is foil/film, not "MKP", but it is PP and pulse-rated, which is better for this duty.

Ordering code: FKP1U + capacitance code + size code + "00" (2-pin) + tolerance letter (M 20 percent, K 10 percent, J 5 percent) + S (bulk) + SD (6-2 mm pin). Tolerance 10 percent (K) is the stocked one; J (5 percent) is on request/limited.

| Value | Exact PN (10 percent, bulk) | W x H x L mm | Pitch | Stock and price (findchips, 2026-11-28) |
| --- | --- | --- | --- | --- |
| 1.0 nF | FKP1U011004D00KSSD | 7 x 14 x 18 | 15 mm | TME listing 4800 pcs, min 278, $0.26 ea; Mouser 22 pcs (1 $1.00, 10 $0.582, 100 $0.442); Unikey 1219 pcs min 669 $0.4486 at 100; Future 1200 bulk min 1600. Alt form: FKP1U011005A (5 x 14 x 26.5, PCM 22.5), stock not checked |
| 2.2 nF | FKP1U012205D00KSSD (Mouser alias FKP1-2200/2KV/10P22) | 7 x 16.5 x 26.5 | 22.5 mm | Mouser alias FKP1-2200/2KV/10P22 1529 pcs in stock (1 $3.01, 10 $2.18, 50 $1.88, 100 $1.66); Mouser FKP1U012205D00KSSD 0 pcs; Unikey 460 pcs min 417 $0.721 |
| 3.3 nF | FKP1U013305D00KSSD (Mouser alias FKP1-3.3N/2000/10 at TME) | 7 x 16.5 x 26.5 | 22.5 mm | Verical 1739 pcs (250 $0.9185, 500 $0.8854, 1000 $0.8565; min 86 at $1.0017); Unikey 1000 pcs min 120 (50 $0.9364, 200 $0.7148); Mouser 0 pcs (1 $1.42, 10 $0.843); Newark 0 pcs (5 $1.52, 10 $0.869) |

Notes:
- 1.0 nF has few units in US stock (Mouser only 22); TME and Unikey hold volume but with minimum-pack quantities (278 / 669 / 1600 pcs), which is poor for qty 1 plus spares. 2.2 nF in 1 pc is available at Mouser (alias PN above, 1529 in stock). 3.3 nF: Verical and Unikey have stock but with minimum quantities (86 / 120); Mouser and Newark show 0 stock (backorder). Recommended: buy 1.0 nF and 2.2 nF at Mouser (qty 3-5 each, about $2-4 each at single-piece pricing) and the 3.3 nF either from Verical (86 min, about $86) or by waiting for Mouser restock; as a fallback, paralleling 1.0 nF + 2.2 nF gives 3.2 nF at 2 kV.
- Capacitance tolerance: FKP 1 is 20/10/5 percent by option (the datasheet lists +/-20 percent, +/-10 percent, +/-5 percent); the plan measures each cap before fitting, so 10 percent is adequate.
- Other candidates (KEMET R76 / PHE450, Vishay MKP1837 / MKP385): UNVERIFIED for 1.0 / 2.2 / 3.3 nF at 2 kV DC; not looked up because WIMA FKP 1 already covers all three values with exact PNs.
- Pulse capability for reference (datasheet, 2000 VDC): max pulse rise time 51000 V/us for 1000-2200 pF, 29000 V/us for 3300-6800 pF.

Sources: https://www.mouser.com/datasheet/3/558/1/e_WIMA_FKP_1.pdf ; https://www.findchips.com/search/FKP1U011004D00KSSD ; https://www.findchips.com/search/FKP1U012205D00KSSD ; https://www.findchips.com/search/FKP1U013305D00KSSD

### 9. CCFL inverter module (battery-fed, small, about 1 kVrms class)

| PN | Mfr | Input | Output | Status | Stock / price (findchips 2026-11-27) |
| --- | --- | --- | --- | --- | --- |
| CXA-M10A-L | TDK | 5 V nom (4.75-5.25 V), 5-pin module, 15 mm max height | max lamp current 12 mA, switching frequency max 35 kHz; output voltage and power UNVERIFIED (datasheet 403) | OBSOLETE (part life cycle code "Obsolete" per findchips/IHS) | Quest Components (independent broker, not authorized): 72 pcs, $121.88 @1, $107.81 @19, $103.13 @38; second Quest lot 4 pcs, $176.00 @1, $167.20 @2, $158.40 @4 |
| CXAL0524NJL (CXA-L0524-NJL family; the CXA-L0505-NJL search resolved to this PN) | TDK | 24 V nominal (per distributor description "EL/CCFL Inverter ... 24V 1.5kV") | 1.5 kV (per distributor description; rms/peak, frequency, power UNVERIFIED); RoHS: Not Compliant | Not marked obsolete on findchips, but RoHS non-compliant legacy part; likely last-time-buy class: UNVERIFIED | ComSIT USA (broker, RFQ only): 60 pcs in Germany, no price shown |
| CXA-L0505-NJL | TDK | 5 V (by PN convention, UNVERIFIED) | UNVERIFIED | No findchips listing found for this exact PN | none found |
| CXA-L10A | TDK | UNVERIFIED | UNVERIFIED | No findchips listing | none found |
| JKL BXA-series, Endicott | JKL Components / Endicott | UNVERIFIED | UNVERIFIED | UNVERIFIED (search tools returned nothing usable for these; no attempt reached a datasheet) | UNVERIFIED |

- Net finding: the TDK CXA family is end-of-life; only broker stock exists (Quest, ComSIT). No authorized-distributor stock found for any CCFL inverter on findchips. A surplus/broker buy is the only route confirmed; output voltage/frequency/power for the 1 kVrms-class requirement is not confirmed for any part (UNVERIFIED: TDK CXA-M10A datasheet is at https://4donline.ihs.com/images/VipMasterIC/IC/TDKC/TDKCD00033/TDKCD00033-9-50.pdf but returned 403).
- Sources: https://www.findchips.com/detail/CXA-M10A-L/TDK-Corporation ; https://www.findchips.com/detail/CXAL0524NJL/TDK-Corporation

### 10. Fibre trigger: TOSLINK class pair + gate driver

| Item | Finding |
|---|---|
| TX: TOTX1350(F) (Toshiba) | Toshiba site: "Not Recommended for New Design". Plastic-fibre 650 nm LED transmitter, DC to 10 Mb/s, LED-only: "An external LED drive circuit is required". Supply 4.75-5.25 V, through-hole. Newark 147 ($9.18 @1, $6.64 @10, $6.36 @25); Farnell UK 122 (GBP 8.19); Unikey (broker) 119 @ \~$8.60. TOTX1350(V,F): Newark 0 ($15.25 @1). |
| RX: TORX1350A(F) (Toshiba, datasheet 2020-03-12) | NRND. 5 V supply (4.75-5.25 V, abs max 6 V); CMOS-level output (V(OH) 4.5 V typ at 4.75 V, V(OL) 0.1 V typ), so it is a 5 V logic part, NOT 3.3 V. DC to 10 Mb/s, up to 100 m APF, I(CC) 9 mA typ / 20 mA max, I(OH)/I(OL) +/-2 mA. Pins: 1 OUT, 2 GND, 3 VCC. Stock: Verical TORX1350A(F) 10 ($10.68 @1) and 5 (min 5, $11.38); TORX1350(F): broker (Quest) 54 @ $13; Vyrian 471 (RFQ). |
| Broadcom HFBR-1521Z / HFBR-2521Z | HFBR-1521Z: Newark 693 ($17.73 @1, $15.98 @10); TME 107 ($14.42 @1); Mouser 0 ($19.80 @1). HFBR-2521Z: Newark 0 ($17.90 @1); TME 1 ($11.87 @1); Mouser 0 ($19.80 @1). UNVERIFIED: supply range, receiver output logic level, lifecycle (no Broadcom datasheet fetched; broadcom.com URL guess returned 404). |
| Everlight PLT133 / PLR135 | PLT133 appears only at brokers (Quest, Bristol and similar); no authorized stock found. PLR135 not checked. UNVERIFIED: supply range, logic level, status. |
| Gate driver: UCC27517 (TI) | Datasheet "UCC2751x" Rev D: VDD 4.5-18 V; 4 A peak source and 4 A peak sink; inputs TTL and CMOS compatible and independent of supply voltage; packages 5-pin DBV (SOT-23) and 6-pin DRS (3 mm x 3 mm WSON). SMD only, no DIP. Stock 2026-11-27: UCC27517DBVR Mouser 317 ($1.00 @1), TME 4113 ($0.56 @50), Verical 13; UCC27517ADBVT Newark 38 ($1.29 @1), Verical 250; UCC27517AQDBVRQ1 Mouser 9257 ($1.62 @1). A 10 V or higher gate drive from a battery rail is inside the 4.5-18 V range. |
| Gate driver: TC4420 (Microchip), DIP-8 | TC4420CPA: Mouser 163 ($2.02 @1), Newark 1233 ($2.02 @1, $1.80 @10), Verical 348. TC4420EPA: Mouser 523 ($2.02 @1), Newark 378 ($2.02 @1), Verical 480, Onlinecomponents/Master 480. SOIC TC4420COA: Newark 1742 ($1.80 @1). UNVERIFIED: supply range and peak current (microchip.com datasheet returned 403; the DIP-8 package itself is confirmed by the stocked PNs). |
| Not checked | MIC4420, MIC4429, TC4429, IXDN609: not looked up, so no status, stock or price. |

Recommendation: for a through-hole prototype pair, TOTX1350(F) (Newark, in stock, NRND) plus TORX1350A(F) (Verical, 10 pcs, NRND) is the only TOSLINK-class pair found with a confirmed 5 V CMOS output; HFBR-1521Z / 2521Z (Newark 693 TX; RX Newark 0, TME 1) is the in-production alternative once its datasheet is read. Because the TX is LED-only, add the external LED drive. For the gate driver, UCC27517 (SOT-23-5, needs a carrier) is the confirmed-range part at 4.5-18 V; TC4420CPA/EPA is the DIP-8 option once its supply range is read. Both TOSLINK parts are NRND, so buy spares in one order.

Sources: https://toshiba.semicon-storage.com/ (TOTX1350 and TORX1350A product pages, docget PDF 2020-03-12) ; https://www.ti.com/lit/ds/symlink/ucc27517.pdf ; https://www.findchips.com/search/TOTX1350 ; https://www.findchips.com/search/TORX1350A ; https://www.findchips.com/search/HFBR-1521Z ; https://www.findchips.com/search/UCC27517 ; https://www.findchips.com/search/TC4420

### 11. Fuses (5x20 mm time-lag) with blow-time data

GATE PN CORRECTION: Schurter 0034.3110 is a 200 mA fuse, not 63 mA. The Schurter FST 63 mA part is 0034.3105 and the 5 A part is 0034.3124 (Schurter FST 5x20 datasheet via Farnell).

(a) 5 A time-lag rail fuses and holders
- Fuse: Littelfuse 0218005.HXP (cartridge, 100-pc pack suffix H; 0218005.MXP is the 1000-pc pack). 250 VAC rated, glass, 5x20 mm, interrupting rating 50 A @ 250 VAC (datasheet table, 5 A row). Cold resistance about 0.0104 ohm, max voltage drop at rated current about 100 mV. Nominal melting I2t: UNVERIFIED for Littelfuse (flattened table, about 111 A2s); Schurter FST 0034.3124 lists 102 A2s typ.
- IEC 60127-2 sheet 3 clearing times for ratings 0.125-6.3 A (so the 5 A fuse): 1.5x: 60 min min; 2.1x: 120 s max; 2.75x: 600 ms min / 10 s max; 4x: 150 ms min / 3 s max; 10x: 20 ms min / 300 ms max.
- Stock and price (findchips, 2026-11-28): Mouser 0218005.HXP 29903 pcs (1 $1.36, 10 $1.25, 50 $1.04, 100 $0.955); Mouser 0218005.MXP 8038 pcs (1 $1.29, 10 $1.20); TME 10534 pcs (1 $0.16, 100 $0.158); Newark 432 (1 $1.80, 25 $1.42); RS 1031 (1 $1.34). Alternate: Schurter 0034.3124 (stock not checked). Recommend buy 2 plus a couple of spares (about $6 at Mouser).
- Holder/clip: Littelfuse 01000056Z PCB fuse clip for 5x20 (10 A, 250 V, brass tin-plated; two clips per fuse, order 4 for 2 fuses plus spare). Mouser 41173 pcs (1 $0.44, 10 $0.404, 50 $0.336); TME 1864 (volume pricing); Newark 3330 (5 $0.475). The clip is rated 10 A, so a 5 A fuse is fine. Schurter OGN holders: UNVERIFIED (not looked up). Note the Littelfuse 218 datasheet lists 111/445 PC-mount clips (10 A) and the 345/830 shock-safe holders as recommended accessories.

(b) 63 mA time-lag fuse
- Part numbers: Littelfuse 0218.063HXP (100-pc) / 0218.063MXP (1000-pc); Schurter FST 0034.3105 (NOT 0034.3110). Bel 5ST 63-R: UNVERIFIED (not looked up).
- Ratings: 250 VAC, glass 5x20 mm; Littelfuse interrupting rating 35 A @ 250 VAC (low-current rows); Schurter FST breaking capacity 35 A @ 250 VAC class. These are AC ratings; no DC voltage rating is given in these datasheets, so do not place this fuse in a kV DC path.
- Littelfuse 0218.063: cold resistance about 14.3 ohm (parsed from the flattened table; check: 0.063 A x 14.27 ohm = 0.90 V), nominal melting I2t about 0.046 A2s (parsed). Schurter 0034.3105: voltage drop at rated current 1300 mV typical, 3000 mV max; melting I2t 0.0401 A2s typical (at 10 x In).
- IEC 60127-2 sheet 3 points (applies to 0.032-0.100 A, i.e. includes 63 mA; both datasheets agree), as multiple of 63 mA:

| Multiple | Current | Opening time (min / max) |
| --- | --- | --- |
| 1.5x | 94.5 mA | 60 min minimum (no maximum, must not open) |
| 2.1x | 132 mA | 120 s maximum |
| 2.75x | 173 mA | 200 ms minimum / 10 s maximum |
| 4x | 252 mA | 40 ms minimum / 3 s maximum |
| 10x | 630 mA | 10 ms minimum / 300 ms maximum |

- Estimates for the gate points (interpolated between the limits; the average time-current curve is a graph that was not readable from the extracted text, so these are bounds, not measured):
  - 100 mA (1.59x): just above the 1.5x "must not open for 60 min" point and below the 2.1x "opens within 120 s" point. Expect tens of minutes to hours, with no guarantee the fuse opens at all within an hour; do not count on it as a 100 mA protection. UNVERIFIED: curve reading.
  - 160 mA (2.54x): between 2.1x (<= 120 s) and 2.75x (200 ms to 10 s). Log-interpolating the maximum gives at most about 20 s; the minimum is not below 0.2 s. Expect roughly 1-20 s. UNVERIFIED: curve reading.
  - 38 mA rms continuous (0.6x): well below rating, no melt. Power in the fuse about 0.038^2 x 14.3 = 21 mW, drop about 0.54 V (Littelfuse; Schurter spec up to 3 V max at rated). Typical re-rating guidance (about 75 percent of In at 25 C) gives 47 mA for 63 mA, so 38 mA is within it; at elevated ambient re-check with the Littelfuse temperature re-rating curve (graph, not read). Note the 14 ohm series resistance in that branch.
- Stock and price (findchips, 2026-11-28): Littelfuse 0218.063HXP is thin: RS 3 pcs (1 $3.83), Arrow 100 pcs (1 $3.64, 10 $2.97, 100 $1.86) and 1087 pcs (20 $1.12), Sager 800 pcs (300 $2.24). Littelfuse 0218.063MXP: Newark 235 pcs (1 $3.69, 10 $2.86, 25 $2.63). Schurter 0034.3105: Mouser 669 pcs (1 $2.33, 10 $2.15, 50 $1.78, 100 $1.64), TME 694 pcs (1 $2.27, 5 $0.95, 10 $0.82, 20 $0.73), Newark 11400 pcs (1000+ price only), Unikey 2472 (5 $3.55). Recommend: buy 5-10 of Schurter 0034.3105 at Mouser or TME (about $8-20 total), spares for characterization testing since the plan blows them.

Sources: https://www.mouser.com/datasheet/2/240/Littelfuse_Fuse_218_Datasheet_pdf-310015.pdf ; https://www.farnell.com/datasheets/70302.pdf ; https://www.findchips.com/search/0218005.HXP ; https://www.findchips.com/search/0218.063HXP ; https://www.findchips.com/search/0218.063MXP ; https://www.findchips.com/search/0034.3105 ; https://www.findchips.com/search/01000056Z

### 12a. SCR (TO-220, 8-25 A class) + TL431-class shunt reference

SCR candidates (findchips, 2026-11-27, authorized rows only). Datasheet ratings for the SCRs were NOT fetched: UNVERIFIED: V(DRM) and I(T(RMS)) per part; do not infer ratings from the PN.

| PN | Maker / package | Stock and price |
|---|---|---|
| 2N6504G | Littelfuse (also onsemi listing at RS); TO-220 | Mouser 1158 ($4.28 @1, $2.84 @10, $2.42 @100); TME 53 ($3.15 @1, $2.13 @10); Verical 53 ($2.70 @26) and 65; Arrow Americas 65 listed at $0.77 @1 (lot price far below Mouser: UNVERIFIED, treat as suspect); RS 0 |
| 2N6505 to 2N6509 | not searched | UNVERIFIED: stock/price for 2N6505-2N6509 (only 2N6504 was queried) |
| TYN612RG / TYN612MRG / TYN612MFP | STMicroelectronics; TO-220 / TO-220FPAB variants (suffix package mapping UNVERIFIED) | Mouser TYN612RG 2632 ($1.51 @1, $0.64 @10, $0.56 @100); Newark TYN612MFP 459 ($1.65 @1, $1.21 @10, $0.767 @100); TME TYN612RG 230 ($1.35 @1), TYN612MRG 251, TYN612TRG 210, TYN612MFP 142; Verical several lots |
| S6025LTP | Littelfuse; TO-220 (package UNVERIFIED) | Mouser 2244 ($4.59 @1, $2.97 @10, $2.32 @100); TME 729 ($2.36 @50); RS 290 ($2.49 @1); TTI Americas 14700 ($2.47 @50); Onlinecomponents/Master 465 ($1.84 @100); Newark 0 |

TL431-class shunt reference (TI datasheet SLVS543S Rev S, May 2024; TLV431 SLVS139Z Rev Z, June 2024):

| Item | TL431 / TL431A | TLV431 |
|---|---|---|
| Reference | about 2.5 V (0.5% B, 1% A, 2% standard) | 1.24 V |
| Cathode voltage | V(ref) to 36 V | V(REF) to 6 V (abs max 7 V) |
| Cathode current | sink capability 1 mA to 100 mA | recommended 0.1 mA to 15 mA; abs max continuous 20 mA |
| Gate-drive meaning | can sink tens of mA, so it can pull an SCR gate directly | 15 mA recommended ceiling; limited to small-gate parts |
| Packages | SOT-23-3 (DBZ), SOT-23-5 (DBV), SOIC-8, PDIP-8, SOP-8, SOT-89, TO-92 (LP) | DBZ, DBV, LP (TO-92), PK, D, DCK |

| PN | Stock and price (2026-11-27) |
|---|---|
| TL431ACLP (TO-92, TI) | Mouser 2989 ($0.89 @1, $0.637 @10, $0.503 @100); TME 505 ($0.719 @1); Newark TL431ACLPRAG (onsemi) 1428 ($0.526 @5); TL431ACLPR/TL431ACLPM tape and reel at Verical |
| TL431AIDBZR (SOT-23-3, TI) | Mouser 1283 ($0.30 @1, $0.201 @10, $0.155 @100); Verical 1549 ($0.1696 @25); Mouser ATL431AIDBZR (TI automotive-grade variant) 121088 ($0.58 @1); Newark TL431AIDBZR,215 (Nexperia) 103860 ($0.40 @5); TME 0 |

Recommendation: use TL431ACLP (TO-92, hand-solderable, in stock at Mouser) rather than TLV431 where the reference must drive an SCR gate. Cheapest in-stock SCR with real quantity at authorized sellers: TYN612RG (Mouser 2632, $1.51 @1); 2N6504G is stocked but costs more per part. Obtain the SCR datasheet before choosing, since ratings are unverified here.

Sources: https://www.ti.com/lit/ds/symlink/tl431.pdf ; https://www.ti.com/lit/ds/symlink/tlv431.pdf ; https://www.findchips.com/search/TL431ACLP ; https://www.findchips.com/search/TL431AIDBZR ; https://www.findchips.com/search/2N6504 ; https://www.findchips.com/search/TYN612 ; https://www.findchips.com/search/S6025L

Addendum (lead pass, 2026-11-28): TYN612 ratings read from the ST datasheet
DocID7475 Rev 11 (https://www.st.com/resource/en/datasheet/tyn612.pdf):
TYN612RG = 600 V V(DRM)/V(RRM), 12 A I(T(RMS)) (8 A average), I(GT) 15 mA,
TO-220AB; TYN612TRG = same with I(GT) 5 mA. Peak gate current 4 A (20 us),
dI/dt 50 A/us. The TL431's 100 mA sink covers a 15 mA I(GT). 2N6504G and
S6025LTP ratings remain UNVERIFIED (datasheets not read).

### 12b. +/-15 V isolated supply, certified reinforced isolation (about 1-3 W per rail)

Best confirmed candidate: RECOM REM3-1215D family (medical, regulated, dual output). Stock checked 2026-11-27 via findchips.

| Item | Value |
|---|---|
| Mfr PN (pin variants) | REM3-1215D/A, REM3-1215D/C, REM3-1215D/A/CTRL (A vs C = pin/creepage variant; /CTRL adds remote on/off) |
| Package | DIP24 through-hole |
| Input / output | 9-18 VDC in; +/-15 VDC out, +/-100 mA per rail (3 W total, 1.5 W per rail at full load); regulated; output +/-1% |
| Isolation (datasheet) | Reinforced insulation, 250 VAC working voltage, 2 x MOPP per IEC 60601-1 3rd Ed.; 5 kVAC / 1 min test voltage (test voltage is not the working voltage) |
| Fusing | Not internally fused: external slow-blow fuse required |
| Mouser 919-REM3-1215DC | 4 in stock; \$72.54 at qty 1, \$71.20 at qty 5, \$66.31 at qty 7 |
| Mouser 919-REM3-1215DA | 0 in stock; \$73.62 at qty 1 |
| Mouser 919-REM3-1215DACTRL | 0 in stock; \$77.26 at qty 1 |
| Factory listing seen on findchips | REM3-1215D/C: 3 factory stock; \$74.52 at qty 1, \$64.51 at qty 7 |

Buy-vs-scrounge: buy. Stock is thin (4 at Mouser, 3 at factory) and price is about \$72 each, so one pair is roughly \$145. A scrounged module is acceptable only if it carries a visible reinforced/2xMOPP certificate and passes the same lookup gate; do not substitute a non-medical 1-3 kVDC "isolated" module.

Spec confirmations:
- Reinforced isolation, 250 VAC working voltage: CONFIRMED (REM3 datasheet).
- Per-rail power: 1.5 W per rail at +/-100 mA: CONFIRMED. This is only the low end of a 1-3 W-per-rail band.
- UNVERIFIED: REM3-0515D (5 V in, +/-15 V out) price and stock (not retrieved).
- UNVERIFIED: REM6 series (page returned only a parametric fallback), Traco, CUI PQM and Mean Well MPM alternatives (not fetched); no alternative with reinforced isolation was confirmed.
- UNVERIFIED: whether any 3 W-per-rail (6 W total) reinforced +/-15 V module exists in stock; none was found.

Sources:
- https://recom-power.com/rec-p-REM3-0505S!sC.html (REM3 series page; same family as 1215D)
- https://g.recomcdn.com/media/Datasheet/pdf/.fr08cYxY/.t8ff01f7806f1d03b68e7/Datasheet-250/REM3.pdf
- https://www.findchips.com/search/REM3-1215D

### 13. Confirm at order

| Part | Package | Stock and price (2026-11-27) | Notes |
|---|---|---|---|
| CD74HCT4052E | DIP-16 | Mouser 1391 ($1.08 @1, $0.782 @10, $0.622 @100); Mouser CD74HCT4052EE4 499 ($1.11 @1); Verical 7660 and others ($0.68 @552); Rochester 10202 ($0.544 @500) | Active distribution at TI and Harris-branded stock. SN74HCT4052N did not appear in the findchips search for CD74HCT4052E: UNVERIFIED (not searched by its own PN). |
| MCP41010-I/P | PDIP-8, 10 kOhm, 256 taps, SPI | Newark 3237 ($2.04 @1, $1.86 @10, $1.69 @100); Mouser 794 ($2.04 @1, $1.69 @25, $1.67 @120); Verical 241; Onlinecomponents/Master 197; RS 0; Future 0 | Datasheet DS11195C: operating V(DD) 2.7-5.5 V (covers 3.3 V); digital inputs Schmitt, V(IH) 0.7 x V(DD), V(IL) 0.3 x V(DD); single-channel part is 8-pin PDIP or SOIC; 10 kOhm nominal 8-12 kOhm; wiper resistance 73 Ohm typ at V(DD) 2.7 V; wiper resets to mid-scale (80h). |
| LM393P | PDIP-8 | Mouser 16310 ($0.53 @1, $0.35 @10, $0.285 @100); Newark 6644 ($0.53 @1, $0.373 @10, $0.29 @100); TME 313 ($0.33 @1) | LM393N was not seen in the search (UNVERIFIED stock for that suffix). Also listed LM393PT (ST, 4485 at Newark): an ST PN, not the P-suffix DIP. |
| NE5532P | PDIP-8 | Mouser 8756 ($0.81 @1, $0.574 @10, $0.452 @100); TME 1264 ($0.44 @50); Verical 16195; Newark 0 ($1.01 @1) | NE5532AP did not appear: UNVERIFIED. |
| TL072CP | PDIP-8 | TME 2332 ($0.688 @10, $0.614 @100); Mouser 250 ($1.20 @1, $0.869 @10, $0.694 @100); Verical 8; Newark 0 ($1.20 @1); Onlinecomponents (SR Component) 0 | Mouser TL072CP stock is only 250; TME holds the larger stock. |

Recommendation: all five are stocked at authorized distributors in DIP/PDIP; only NE5532P (Newark 0) and TL072CP (Verical 8, Newark 0) need a choice of seller. UNVERIFIED items: SN74HCT4052N, LM393N, NE5532AP.

Sources: https://www.findchips.com/search/CD74HCT4052E ; https://www.findchips.com/search/MCP41010-I%2FP ; https://www.findchips.com/search/LM393P ; https://www.findchips.com/search/NE5532P ; https://www.findchips.com/search/TL072CP ; https://ww1.microchip.com/downloads/en/DeviceDoc/11195c.pdf

### 14. Dual-pole normally-closed footswitch (DC rating at least 2 A at 30 VDC, two independent NC poles)

Result: NO candidate fully confirmed. Best lead is Linemaster 532-SWH, which has two poles but is AC-rated only.

| Candidate | Poles / action | Rating shown | Price and stock | Status |
|---|---|---|---|---|
| Linemaster 532-SWH (Hercules, full shield) | Single stage, momentary, DPDT (Form C: each pole has an NC and an NO contact) | 20 A at 125-250 VAC; no DC rating published | \$170.25 list at Linemaster direct; distributors \$446-\$451 (9 in stock at one findchips distributor, qty 1-100 tiers); Verical also lists it | UNVERIFIED: DC rating at 30 VDC; UNVERIFIED: NC terminal labelling (page does not say "normally closed" explicitly) |
| Linemaster 511-B2A / 511-B4A | Two-stage (two actuation steps) | AC only | not priced | Not acceptable: two-stage is not two independent NC poles |
| Linemaster Atlas 936-SWH | Single pole | DC13 2.5 A at 24 VDC (the only Linemaster model found with a DC rating) | not priced | Not acceptable: one pole, and 2.5 A at 24 VDC does not cover 30 VDC |
| Linemaster 632-S | not retrieved | not retrieved | not retrieved | UNVERIFIED: poles, NC action, DC rating, price, stock |
| Herga | not retrieved | not retrieved | not retrieved | UNVERIFIED: any dual-pole NC model, DC rating |
| Steute | not retrieved | not retrieved | not retrieved | UNVERIFIED: any dual-pole NC model, DC rating |
| SSC | not retrieved | not retrieved | not retrieved | UNVERIFIED: any dual-pole NC model, DC rating |
| Amazon generic footswitches | typically SPDT or SPST | AC rating only, if any | cheap | Not acceptable: no stated DC rating and no stated NC pole count |

Notes:
- "DB" (double break) Linemaster models must be wired with both breaks on equal-voltage sources of the same polarity; they are not two independent poles.
- An AC-only rating is not a DC rating. Do not assume a derating; a DC rating from Linemaster or a datasheet would settle it.

Buy-vs-scrounge: a scrounged footswitch is acceptable only if the label or datasheet shows a DC rating covering at least 2 A at 30 VDC and two independent NC poles; otherwise it fails the lookup gate. For purchase, 532-SWH is the only dual-pole Linemaster found; Linemaster direct (\$170.25) is far cheaper than distributors (about \$446-\$451), conditional on a DC rating being obtained.

Sources:
- https://linemaster.com/cdn/manuals/data-sheets/hercules_lit-034_rev_e.pdf
- https://linemaster.com/product/168/hercules-full-shield/
- https://linemaster.com/product/23/anti-trip-hercules-full-shield/
- https://linemaster.com/product/24/anti-trip-hercules-full-shield/
- https://linemaster.com/product/77/atlas-full-shield/
- https://linemaster.com/product-sitemap/
- https://www.findchips.com/search/532-SWH

### 15. Precision shunts and resistors (partial)

#### 15(b). Vishay PR02 (4.7k and 240k)

- 240k: PR02000202403JR500 (2 W, 5 %, +/-250 ppm/K, axial 3.9 x 10 mm). Mouser DISTI 594-5083NW240K0J stock 9419 (findchips, 2026-11-28); price \$0.41 @1, \$0.263 @10, \$0.177 @100, \$0.123 @1000. Future: reel 5000 min, 14 wk lead. Bristol: 1496 (AEC-Q200 T/R).
- 4.7k: PR02000204701JR500 (2 W, 5 %, +/-250 ppm/K); Mouser 17016 in stock (earlier lookup this session).
- Max working voltage: 500 VDC per RS listing for the 4.7k part. UNVERIFIED against the Vishay PR02 datasheet (guessed datasheet URL returned 404; not found in 2-3 tries).
- PN pattern: PR02 000 20 + 4 digits value code (2403 = 240 x 10^3, 4701 = 470 x 10^1) + J (5 %) + R500 (reel/bulk code) - the trailing R500 is a packaging code; A100 is the ammo-pack variant (e.g. PR02000202200JA100 appears in findchips popular list).

#### 15(c). Vishay VR25 / VR37 / VR68 (datasheet doc 28907)

Source: https://www.vishay.com/docs/28907/vr25vr37vr68.pdf

| Type | Power | Max working voltage | Range | Tolerance series |
| --- | --- | --- | --- | --- |
| VR37 | 0.5 W | 3500 V | 100 kohm to 33 Mohm | 1 % E24/E96, 5 % E24 |
| VR68 | 1 W | 10 kV | 100 kohm to 68 Mohm | 1 % only up to 9.1 Mohm |

- Both start at 100 kohm: a 43 kohm tap and the 4.7k are NOT VR parts (use PR02 or a thin-film for 43k, see 15(d)).
- 240k exists in VR37: VR37000002403FA100 (1 %, A1 = ammo/bulk code). Newark: 0 stock, min qty 1000, \$0.182 @1000 (findchips, 2026-11-28). Mouser has the family but 0 stock on the 5.1M (below).
- 5.1M exists in VR37: VR37000005104FA100 (1 %). Mouser DISTI 594-VR37000005104FA1: stock 0 (findchips 2026-11-28); price \$0.79 @1, \$0.445 @10, \$0.27 @100, \$0.182 @1000. Lead time not shown; UNVERIFIED current factory lead time.
- PN scheme: VR37 + 000 + 3-digit value digits + multiplier digit + tolerance letter (F = 1 %, J = 5 %) + packaging (A1xx) - e.g. 5104 = 510 x 10^4 = 5.1 Mohm; 2403 = 240 x 10^3 = 240 kohm.
- VR68 1 W/10 kV: values to 68 Mohm exist but 1 % tolerance only to 9.1 Mohm, so 5.1M at 1 % is available in VR68 as well. VR68 5.1M PN UNVERIFIED (not looked up).

#### 15(a). Shunts

- 0.33 ohm: Vishay WSL2512R3300FEA (2512, 0.33 ohm, 1 %, 1 W, +/-75 ppm/K, sulfur-resistant pad, metal strip, 2-terminal). Stock (findchips 2026-11-28): Mouser 58444 (\$0.68 @1, \$0.403 @10, \$0.278 @100, \$0.202 @1000); Newark 21066; Arrow/Verical/TTI in stock, TME 120. Variants: WSL2512R3300FEB (Mouser 60, \$1.56 @1, other reel code), -FBA bulk 0 stock.
- Power is 1 W at 70 C, not "a few W": for 2-3 W use a derated approach (two or more in parallel/series, or a 2 W+ part). UNVERIFIED: a 2-3 W 0.33 ohm 4-terminal Kelvin part (WSLP2512 and WSK2512 guessed PNs R3300 returned no results; WSK2512 exists only as 0.01 ohm in findchips, Newark 1580).
- 1.2 ohm and 20 ohm 0.1 % low-tempco: UNVERIFIED (guessed PNs PTF5620R000BYEB and MRS25000C2000BC100 returned no results; budget exhausted, not located in 2-3 tries). The 1 % MRS25000C2000FCT00 (200 ohm) exists, Newark/Farnell 49402, so the Vishay MRS25 family exists; a 0.1 % B-tolerance order code was not found for 20R or 43k.

#### 15(d). 5.1 Mohm x8 and 43k 0.1 %

- 5.1 Mohm x8: Vishay VR37000005104FA100 (1 %, 3.5 kV working) as in 15(c); Mouser stock 0 at lookup; \$0.79 @1, \$0.27 @100 so 8 plus spares is about \$2-6 (UNVERIFIED lead time; check Mouser back-order or Newark before committing). VR68 (10 kV) 5.1M PN UNVERIFIED. Ohmite Slim-Mox and Caddock MX 5.1M: UNVERIFIED (web search returned unrelated results; PN not located). Tempco of VR37: UNVERIFIED from datasheet read (not extracted).
- 43k 0.1 %: UNVERIFIED. Closest verified: Vishay MRS25000C4302FCT00 (43k, 1 %, 0.6 W axial metal film), Newark/Farnell 43340 in stock, \$0.157 @10 (Newark). The 0.1 % codes tried (MRS25000C4302BCT00, ...BC100) returned no results. Fallback: two series/parallel E96 0.1 % parts or request exact order code from Vishay MRS25 datasheet.

### A1. 47 uF 400 V film DC-block cap x4 (and 22 uF fallback)

Lead pass, 2026-11-28, from the Vishay MKP1848C DC-Link datasheet (doc 26015,
rev 09-Aug-2023) and findchips. MKP1848C is metallized polypropylene, 5%,
lowest rated voltage 500 VDC at 85 C (600 V at 70 C, 350 V at 105 C). There is
no 47 uF value: the 500 V series steps 45 uF / 50 uF.

| Need | Exact PN | Size w x h x l, pitch | Authorized stock (2026-11-28) | Price |
|---|---|---|---|---|
| 47 uF 400 V (use 50 uF 500 V) | MKP1848C65050JP4 (4-pin) | 30 x 45 x 42 mm, P1 37.5 mm, P2 10.2/20.3 mm | Mouser 153; Newark 63; TTI (min 63) | Mouser $26.32 @1, $21.24 @10 |
| same, 2-pin | MKP1848C65050JP2 | as above | Mouser 0 (min 63) | $19.31 @63 |
| same, alt pin code | MKP1848C65050JP5 | as above | Mouser 29 | $24.88 @1 |
| 45 uF 500 V | MKP1848C64550JPx | 30 x 45 x 42 mm | not checked | UNVERIFIED |
| 22 uF 450 V fallback (use 22 uF 500 V) | MKP1848C62250JP2 / JP4 | 21.5 x 38.5 x 42 mm, P1 37.5 mm | Mouser 0, RS 0 (min 91) | $8.99-9.27 @91 |

Recommendation: buy 4 x MKP1848C65050JP4 at Mouser (about $105, against the
plan's \~$60). The 2 x 22 uF option is not available in small quantities
(minimum 91). KEMET C4AQ / CDE 944U / WIMA DC-LINK alternatives: UNVERIFIED
(not looked up).

Sources: https://www.vishay.com/docs/26015/mkp1848cdclink.pdf ;
https://www.findchips.com/search/MKP1848C65050JP ;
https://www.findchips.com/search/MKP1848C62250JP

### A3 extra. Medical 2xMOPP DC-DC, 5 V out (qty 2)

| Mfr PN | Package | Input / output | Distributor, stock, unit price at qty 2 |
|---|---|---|---|
| REM3-0505S/A | DIP24 | 4.5-9 VDC in; 5 VDC out, 600 mA (3 W); regulated | TME: 24 in stock; \$59.62 at qty 1, \$54.62 at qty 7 (qty 2 about \$59.62). Mouser 919-REM3-0505S/A: 22 in stock; \$66.72 at qty 1, \$64.24 at qty 5 (qty 2 = \$66.72). Factory listing: 30 stock; \$67.76 at qty 1. |
| REM3-0505S/C | DIP24 | same as /A | Mouser: 9 in stock; \$66.72 at qty 1, \$64.24 at qty 5. TME: 0 in stock (\$61.22 at qty 1). Factory listing: 50 stock; \$67.76 at qty 1. |
| REM3-0505S/A/CTRL | DIP24 | same plus remote on/off | Mouser: 0 in stock; \$69.90 at qty 1. TME: 0. Factory listing: 7 stock; \$71.14 at qty 1. |
| REM1-0505S | SIP7 | 4.5-5.5 VDC in; 5 VDC out, 200 mA (1 W); UNREGULATED | Mouser 919-REM1-0505S: 1698 in stock; \$18.99 at qty 1, \$17.77 at qty 5 (qty 2 = \$18.99). RECOM direct listing: 2553 in stock; \$19.16 at qty 1. Another listing: 550 in stock plus 150 factory; \$16.93 at qty 5. |

Dates: all stock and price figures seen on findchips on 2026-11-27.

Spec confirmations:
- REM3-0505S: reinforced insulation, 250 VAC working voltage, 2 x MOPP (IEC 60601-1 3rd Ed.), 5 kVAC / 1 min test: CONFIRMED. Not internally fused; external slow-blow fuse required. Pin variant /A vs /C changes external creepage (>14.64 mm vs >19.72 mm per datasheet).
- REM1-0505S: reinforced insulation, 250 VAC working voltage, 2 x MOPP, 5.2 kVDC test: CONFIRMED (RECOM REM1 page). Unregulated, so output varies with load and input.
- UNVERIFIED: REM1 datasheet-level numbers for output ripple and load regulation (only the product page was read).

Buy-vs-scrounge: buy. REM1-0505S is the cheap and well-stocked option (about \$38 for two); REM3-0505S is about \$120-135 for two and is regulated. Scrounged medical modules are acceptable only with a readable certificate and the same lookup-gate checks.

Sources:
- https://recom-power.com/rec-p-REM3-0505S!sC.html
- https://g.recomcdn.com/media/Datasheet/pdf/.fr08cYxY/.t8ff01f7806f1d03b68e7/Datasheet-250/REM3.pdf
- https://recom-power.com/rec-p-REM1-0505S.html
- https://www.findchips.com/search/REM3-0505S
- https://www.findchips.com/search/REM1-0505S

## Notes

- DigiKey, Mouser, Octopart, Newark (direct), littelfuse.com, microchip.com
  and proto-advantage.com refused automated fetch (403/404); their stock
  comes only from findchips rows. DigiKey does not appear in findchips, so
  DigiKey stock is UNVERIFIED for every item.
- "Stock 0 with a price" means a factory-order listing; lead times were
  not readable (UNVERIFIED for every backordered item).
- Pump-power assumption for item 7: about 3 W continuous (stated in the
  section); the clamp count and ballast follow from it.

Prior art / docs checked: findchips aggregation pages per PN; TI, Broadcom
(AV02-0956EN), IXYS DS100187C, Toshiba, ST DocID7475, onsemi 1N5333B/D,
WIMA FKP 1, Littelfuse 218, Schurter FST, Vishay VR37/VR68 (28907) and
MKP1848C (26015), Standex H series (Aug 2025), Pickering 67/68 series page,
Hammond 166, RECOM REM1/REM3, Linemaster Hercules datasheets.
