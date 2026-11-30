# REG-CIC-3 — Lattice corroboration of the nine non-P-256 streams: RESULTS

Executed 2026-11-14 (this VM). Driver: `reg_cic_3_recovery.py` (this
directory), importing `recover()` / `walk_back()` unchanged from the
validated construction `review-artifact/code/lll_recovery2.py` (the same
import pattern as the P-256 precedent `lll_recovery_876_run.py`).
Per-run raw outputs: `lll_recovery_<run>.json` in this directory;
machine summary: `summary.json`.

## Verdict

**All nine runs corroborated.** For every one of the nine non-P-256 runs,
the HNP/LLL recovery, given that run's published seed bytes alone,
recovered the stream state; the walk-back landed on an srand48-form
initial state (low 16 bits 0x330E); the recovered timestamp equals
Anthropic's archived timestamp for the run; and the published seed occurs
at exactly the run's published position — and at no other position — in
the recovered stream's prefix. The P-256 control, run through the
identical path, reproduces the precedent exactly (initial state
0x33F507E2330E, t = 871,696,354, 36,821 walk-back steps).

**Consequence (per the register remedy): the per-run "conditional on
Anthropic's unrefereed reconstruction" qualification is discharged for
the stream premise.** The multi-run counts no longer rest on the single
unrefereed reconstruction for *which stream each published seed sits on,
at which position, and from which initial timestamp* — each of the nine
is now independently recovered from the published seed bytes. (What the
recovery proves is stream membership and position, with the timestamp
and single initial state they imply; it does not prove a single-session
origin or uniqueness over other initial states in a time window — the
strength the article's Scope and Limits already assigns the P-256
construction, inherited unchanged. The counts remain conditional on the
anchored-root model where REG-CIC-4 applies, and on the enumeration
itself.) Integration into the manuscript is fix-pass work; the
manuscript was not edited here.

## Per-run verdict table

| Run | Recovered | Seed → published b (A.6.4 guard) | Walk-back steps | Initial state | t recovered | t = Anthropic's | Position |
|---|---|---|---|---|---|---|---|
| P-192 | yes | yes | 2,761 | 0x337f160e330e | 863,966,734 (1997-05-18 14:45:34 UTC) | yes | 139, unique in prefix |
| P-224 | yes | yes | 140,501 | 0x3524db77330e | 891,607,927 (1998-04-03 12:52:07 UTC) | yes | 7,026, unique in prefix |
| P-384 | yes | yes | 53,741 | 0x34083320330e | 872,952,608 (1997-08-30 14:50:08 UTC) | yes | 2,688, unique in prefix |
| P-521 | yes | yes | 22,701 | 0x33ea7264330e | 871,002,724 (1997-08-08 01:12:04 UTC) | yes | 1,136, unique in prefix |
| prime192v2 | yes | yes | 120,241 | 0x337f160e330e | 863,966,734 (1997-05-18 14:45:34 UTC) | yes | 6,013, unique in prefix |
| prime192v3 | yes | yes | 104,541 | 0x337f160e330e | 863,966,734 (1997-05-18 14:45:34 UTC) | yes | 5,228, unique in prefix |
| prime239v1 | yes | yes | 43,681 | 0x337b306f330e | 863,711,343 (1997-05-15 15:49:03 UTC) | yes | 2,185, unique in prefix |
| prime239v2 | yes | yes | 46,381 | 0x337b306f330e | 863,711,343 (1997-05-15 15:49:03 UTC) | yes | 2,320, unique in prefix |
| prime239v3 | yes | yes | 60,941 | 0x337b306f330e | 863,711,343 (1997-05-15 15:49:03 UTC) | yes | 3,048, unique in prefix |
| P-256 (control) | yes | yes | 36,821 | 0x33f507e2330e | 871,696,354 | yes (precedent) | 1,842, unique in prefix |

Cross-run consistency, obtained without being assumed: the three runs of
the 192 family (P-192, prime192v2, prime192v3) — three *independent*
recoveries from three different published seeds — walk back to the
identical initial state 0x337f160e330e, and the three prime239 runs to
the identical 0x337b306f330e, matching the shared-session structure of
the archived record.

## Input provenance (recorded because it differs from the scoping note)

The scoping file expected all ten published seed strings in
`battery_results.json`'s `transcription`. In fact that section carries
seed bytes for only four runs (P-192, P-224, P-384, P-521 — taken there
from OpenSSL's `ec_curve.c`); the five X9.62 runs (and P-256) are marked
"absent from openssl_seeds.txt; unevaluated" — the track's extraction
file was incomplete (P-256's seed is likewise in `ec_curve.c`, as
`_EC_X9_62_PRIME_256V1`, and is the FIPS 186-2 constant the precedent
used). For the five X9.62 runs the published seed bytes were therefore
taken from the same authoritative source the transcription itself used —
OpenSSL `ec_curve.c` (openssl/openssl master, `crypto/ec/ec_curve.c`,
fetched 2026-11-14) — read directly from the `_EC_X9_62_PRIME_192V2/V3`
and `_EC_X9_62_PRIME_239V1/V2/V3` records. Before any lattice work, each
seed was tied to its published curve by the guard in the table's third
column: the archived pipeline's A.6.4 derivation from the seed
reproduces the published coefficient b printed in the same `ec_curve.c`
record (P-224 under its negated-root convention). Anthropic timestamps
and published indices are the archived record's
(`viability_pipeline.RUNS`, identical to `reproduce_seeds.py`).

One guard event worth recording: on the first pass the P-521 b-guard
failed. The cause was a one-nibble transcription slip in this run's own
input table (an inserted hex digit in the b constant, which shifted the
tail), not a property of the seed or the curve — the derived b matched
the canonical published P-521 b once the constant was corrected against
the source, and the full set was re-run clean. The guard exists for
exactly this; the recovery results were never in question (P-521's
recovery, timestamp, and position checks had already passed), but the
record should show the catch rather than hide it.

## Recorded asymmetry (scoping step 4)

The P-256 pattern checked a second, earliest-skip candidate (876)
because its seed bytes are archived in the track record. For the nine
runs here, no earliest-skip seed bytes are archived anywhere in the
track, so the skip-position check was not applicable; each run's
corroboration is the published-candidate recovery plus the timestamp
agreement plus the unique-position verification above. This asymmetry
is recorded, not papered over: the discharge statement is about the
stream premise of the published selections and the counts built on the
streams' prefixes as enumerated; a skip-position recovery for the other
runs would require their skip seeds as published-record inputs, which
do not exist (the skips are enumeration outputs, not published
constants).

## Runtime

Ten recoveries (nine runs + control) completed in ~11 s wall on this VM
under Brainpool-campaign contention (LLL ≈ 0.2–0.8 s per recovery; the
walk-backs and forward position scans dominate the rest). No PARI, no
Kaggle, no interaction with the REG-CIC-2 campaign.
