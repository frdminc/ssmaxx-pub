# Design Review Prompt — AD2 Stimulator Design Record

You are an independent senior electrical design reviewer. Your task is a
full technical review of the design record below. You have no stake in the
design and no prior context; judge it only as written. The record includes prior review notes. Verify the design on its own merits and assess whether recorded decisions hold.

## What to review

The single file `docs/design-record.md` in this repository is
the complete design record for a two-channel electrical stimulator for human
human-subject, TENS-adjacent: CH-A (stereo constant-current biphasic/triphasic
stage, 0–100 mA, 20–4000 Hz / 1–100 Hz Lo mode, per-channel phase offset) and
CH-B (high-voltage capacitive-discharge stage, 300–1500 V storage, 1–30 Hz,
≤9.4 mJ/pulse), driven by a Digilent Analog Discovery 2, with a four-domain
isolation architecture (D0 PC / D1 D2 channel secondaries / D3 HV), relay
watchdog + mechanical panic chain, and a host-side controller (Windows,
WaveForms SDK). Assumptions: consensual adult use, sober operator present;
load model 500 Ω–10 kΩ resistive, small-area output terminal to
large-area return for CH-B; through-hole soldering only; budget-conscious;
one custom PCB run acceptable.

## Review method

1. Read the whole record once before commenting.
2. Review each section in this order, and report findings per section:
   CH-A (§2), CH-B (§3), ISO (§4), CTRL (§5), SAFE (§6), tests (§7),
   waveform library (§8), build path/BOM (§9).
3. For each finding, classify: ERROR (electrically wrong as stated),
   GAP (missing analysis or bound), RISK (plausible but unproven),
   or QUERY (unclear; ask).
4. Check every number you can: arithmetic, worst-case direction of
   tolerances, unit consistency, ratings vs. applied stress (voltage,
   current, power, energy), and whether "by construction" claims actually
   follow from the stated topology.
5. Verify part-existence facts where you can from knowledge (do not
   fabricate; mark UNVERIFIED where uncertain): package, basic ratings,
   whether the part class plausibly exists as described.
6. Check the single-fault table (§6) for completeness: enumerate fault
   modes you believe are missing, and for each existing row verify the
   claimed hardware bound actually follows from the circuit.
7. Check the commissioning tests (§7) actually cover every UNVERIFIED marker
   and every "measured at commissioning" claim in the record; list any
   claim with no covering test.
8. Prior review disposition audit (Appendix A + record): for each item
   prior dissents address, decide whether the recorded reconciliation is sound.
   Call out any place the record still claims as fact what is actually an
   unverified estimate.
9. Do not propose redesigns unless an ERROR forces it; prefer the minimal
   change that fixes the finding. Where you propose a change, state the
   exact section, the current text's flaw, and the corrected value/text.
10. End with: overall verdict per section (SOUND / SOUND-WITH-CHANGES /
    NEEDS-WORK), the top three risks ranked, and a consolidated list of
    every number in the record you could not verify.

## Output format

Plain markdown. Per section: findings list (ERROR/GAP/RISK/QUERY with
section references and corrected values), then verdict. Then the three top
risks, then the unverified-numbers table. Be specific and quantitative; a
finding without a number or a section reference is not useful.

## Prior review summary (context only — verify, do not assume)

Prior design review comments cover several iterations; the
substantive catches were folded in (compliance-voltage headroom, formal timing
envelope, primary-side sensing ambiguity → secondary readback, tolerance
arithmetic on series chains, varistor ceiling as assumption not fact,
charge-vs-energy dosimetry separation, mux blind-interval observability rule,
request/evidence separation in the stop sequence, reversal of the series-DC-
block fault premise, relay "never interrupts >2 mA DC" rule, and the
withdrawal of "non-injurious" as a claim). the final unresolved design review dissent
is preserved verbatim in Appendix A of the record; the recorded reconciliations
are recorded alongside. Your job includes auditing whether those
reconciliations hold in the text as written.


## Addendum for design review addendum (2026-11-26)

Resource constraint now part of the review context: the build has free access
to the MITERS makerspace (miters.mit.edu). Bench gear available at no cost:
Rigol DS1104Z/MSO5354 scopes, TDK Lambda GEN300-17 (300 V/17 A) and Sorensen
XT 30-2 linear supplies, a Dynaload 100-120-800 programmable CC/CV/CR load
(usable as the sweepable 500 ohm-10 kOhm dummy load), a Yokogawa DL708E
isolated 12-bit scope (barrier-leakage and line-powered measurements), an HP
3312A generator, Metcal soldering/rework, and a Flir A65 thermal camera
(commissioning THERM-1). Available surplus parts may include: filament/tube-output
transformers, HV reed relays, 2.5 kV-class MOSFETs, MKP film caps (1-3.3 nF
and motor-run 400-450 V AC), CCFL inverters, and large electrolytics.

Review implication: when judging a parts choice or a cost line in
docs/ordering-pricing-plan.md, do not flag "expensive" as a defect without checking
the MITERS-equipment table there — bench-gear purchases (scope, supplies,
dummy loads, thermal) are already replaced, and scroungeable parts carry the
"verify ratings + same commissioning tests + never relaxes ISO gates" rule
stated in that document. Do assess whether relying on any MITERS resource
creates a hidden risk (unverified ratings, shared equipment availability,
isolation assumptions), and call it out where it matters electrically.
