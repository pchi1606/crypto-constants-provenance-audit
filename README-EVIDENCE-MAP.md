# Evidence map — public deposit copy

Accompanies the article "Auditing the Provenance of Standardized Cryptographic Constants: A Frozen-Protocol Audit Method, Demonstrated on the NIST P-256 Seed and the Brainpool Curves" (the longer working title under which this package's documents name the article), prepared for submission to IEEE Transactions on Dependable and Secure Computing (single-anonymous review). This package is the public deposit the article's Data and Code Availability statement names: https://github.com/pchi1606/crypto-constants-provenance-audit, deposited under the author's name on November 29, 2026. It was assembled earlier as an anonymized review artifact for a double-blind venue that is no longer the target. Its content is unchanged from the assembled package apart from the deposit note in README.md, one disclosed line in records/PREREGISTRATION-RECONCILIATION.md, and a regenerated hash manifest. Author identifiers appear as deposited; no identifier awaits restoration.

## One-command verification of the headline numbers

```bash
bash reproduce.sh        # runs verify.py; requires only python3
```

`verify.py` is a consistency checker of the frozen records (compares stored headline fields; recomputes no curve order): it compares, in pure Python and without PARI/GP, the stored headline fields in the frozen data files in `data/` (candidate 876's stored prime-order panel outcome / cofactor / position field, candidate 1,842's stored fields and documented-value match flag, and the binary-curve control records) against the values the article prints. The full order computations (PARI/GP `ellcard` /
`ellsea`) are recorded in the data files below; the primality
certificates in `data/primecerts.json` re-verify independently in
PARI/GP (`primecert`).

## Claim → evidence map

| Manuscript claim | Code | Recorded output |
|---|---|---|
| Result I — candidate 876 viable (both tiers), precedes 1,842; published order byte-exact | `verify.py` | `data/battery_results.json`; `data/primecerts.json` |
| Any viable row — deposited order evidence + ECPP certificate id for that row (entry point; states plainly where the deposit carries no per-row order record) | `code/cert_lookup.py --run <run> --candidate <n>` | `data/viable_set_manifest.json`; `data/addendum_batch1.json`; spot-check files; `data/primecerts.json` |
| Method — branch / boundary / planted-rule / synthetic controls | `data/boundary_controls.py`, `data/planted_rule_control.py` | `data/boundary_controls_results.json`, `data/planted_rule_control_results.json`, `data/synthetic_controls_results.json` |
| Result III — binary-curve stream inversion control | `verify.py` | `data/battery_results.json` |
| Result IV — enumeration spot checks, twist sensitivity, derived-quantity sensitivity | `data/spotcheck_enlarged.py`, `data/spotcheck_resume.py`, `data/twist_sensitivity.py`, `data/twist_sensitivity_v2.py`, `data/derived_quantity_sensitivity.py` | `data/spotcheck_enlarged_results.json`, `data/spotcheck_nonviable_results.json`, `data/twist_sensitivity_results.json`, `data/twist_sensitivity_results_v2.json`, `data/derived_quantity_results.json`, `data/addendum_batch1.json`, `data/addendum_fix5b.json` |
| Scope — HNP lattice recovery of the P-256 timestamp and of candidate 876's position | `code/lll_recovery2.py`, `code/lll_recovery_876_run.py` (earlier iteration: `code/lll_recovery.py`) | `data/lll_recovery2_results.json`, `data/lll_recovery_876.json`, `data/lll_recovery_results.json` |
| Result V — Brainpool constants reproduction (primes, seeds, A, B, G; per-curve offsets; component-level: constants recompute at documented offsets; step-9 class-number condition evaluated for no candidate; group orders counted for one of seven curves; selection path verified for the evaluated arrivals (165 of 3,658 prior arrivals); the tuple score is incomplete on the evaluation-log component) | `code/brainpool_recheck/brainpool_stream_search.py`, `code/brainpool_recheck/brainpool_all_curves_search.py` | `code/brainpool_recheck/brainpool_stream_search_results.json`, `code/brainpool_recheck/brainpool_all_curves_results.json`, `code/brainpool_recheck/brainpool_b_gap_check.json`, `data/brainpool_ab_all_curves.json`, `data/brainpool_per_curve_table.json`, `data/brainpool_stream_hypotheses.json` |
| Result V — Brainpool RFC 5639 A.2 ordered replay (every step-3/7/8 rejection with its seed offset; every step-9 arrival; step-9 point counts) | `code/round6_brainpool_replay_sim.py`, `code/round6_brainpool_count_one.py`, `code/round6_brainpool_count_driver.py` | `data/round6_brainpool_replay_sim_results.json`, `data/round6_brainpool_count_results.json` |
| Method P3 — permutation null: exact per-rule tails (each rule's own pick pattern), family-wise joint Monte Carlo, all-ten union bound | `code/round6_p3_familywise.py` | `data/round6_p3_familywise_results.json` |
| Result V — SHA-256 control; screened cases | `code/audit_cases.py` | `data/audit_cases_results.json` |
| Result IV/V — mundane-alternative corroboration arms (ordinal battery, batch-then-pick grid, per-seed search) | `code/audit_screen_mundane_corrob.py` | `data/screen_mundane_corrob_results.json` |

## Protocol records

- `records/PREREGISTRATION.md` — the complete frozen preregistration
  (amended re-freeze, 2026-10-17; the protocol document as carried
  in this package---a dating that rests on the author's attested record, not on an independently verifiable timestamp). It contains the
  pre-committed decision rules the manuscript's Protocol subsection
  enumerates: Gate-0 halt conditions (§3), the pinned stack and
  viability tiers (§4), the match criterion — a rule explains the data
  only if it reproduces the published selection in all ten runs — with
  the coincidence rule and the look-elsewhere guard (§4b), the binding
  outcome→interpretation table (§6), stop rules and compute caps (§9),
  and the binding hedges (§14).
- `records/PREREGISTRATION-RECONCILIATION.md` — item-by-item
  reconciliation of the preregistration against the reported results,
  including every disclosed deviation.
- `records/EXPANSION-AMENDMENT-2026-11-04.md` — the dated amendment,
  frozen before any expansion run, under which Result V's cases were
  screened and audited. (One line redacted: the internal authority note
  named the author; replaced by a withholding note.)
- `records/EXPANSION-RESULTS.md` — the expansion's results record,
  including its own deviation log.
- `records/CORRECTION-RECORD-brainpool.md` — the independent adjudication
  of the Brainpool countercheck: the original audit's search-scope error
  (steps 1–8 only, search capped at 60 increments, step-9 restarts of
  RFC 5639 A.2 unmodelled), the corrected offsets for all seven curves,
  and the withdrawal of the non-reproduction claim.
- `records/FRAME-AND-GRID-RECORD-2026-11-05.md` — the deposit-side
  record for the round-one dual-check frame (definition, per-run
  allocation, and the absence of its exact total size — the merged
  per-candidate rows are not part of the deposit) and for the B-163
  grid's compute (caps as-planned in the reconciliation record; no
  execution log of the grid's hours exists).

## Environment

PARI/GP 2.19.0 (the build under which the load-bearing orders were computed; the validated 2.15.4 build served the cross-version checks) and Python 3 (standard library plus `sympy`, used for the exact LLL reduction in `code/lll_recovery2.py`). `verify.py` needs no external
dependency.

## Verification classes, the viable-set manifest, and superseded outputs

- `CLAIM-TO-TEST-MAP.md` states, per headline claim, which surface
  supports it and which class of check that is — a seconds-long
  rerun, a certificate verification, a frozen output with a
  regeneration route and cost, or not reproducible from surviving
  records. `verify.py`'s scope is stated there plainly: it checks
  frozen-record consistency for the P-256 headline facts and the
  binary-curve calibration; it does not recompute the enumeration,
  the family-wise calibration, or the Brainpool replay.
- `data/viable_set_manifest.json` is the compact per-candidate file
  for the 199 viable candidates (189 skipped + 10 published) — the
  candidates every headline claim quantifies over — assembled from
  the frozen record by `code/make_viable_manifest.py`.
- `records/SUPERSEDED-OUTPUTS.md` labels the one partially stale
  archived output (`data/round5_analyses_results.json`): which of
  its fields the round-6 recalibration replaced, and which stand.

## What is NOT in this package, stated plainly

- No full per-candidate enumeration file for all 31,625 candidates
  exists; the package holds the battery's per-run outcomes, the viable
  candidates' certificates and manifest, and the spot-check/control/sensitivity
  records listed above. The manuscript's Data Availability statement
  claims exactly this set, no more.
- The 1997 process's own evaluation log does not survive; its absence is
  one of the article's findings (it is what leaves the wall-clock-race
  alternative undecidable), not an omission of this package.
- Several analysis scripts under `code/` and `data/` are archived
  verbatim, as run, and retain the absolute paths of the build sandbox
  in which they executed (the paths name the sandbox account, not a
  person). They are the record of what ran; the runnable verification
  path — `reproduce.sh` / `verify.py` and this map — is path-independent.

## Round-9 addendum (2026-11-05)

Bulk dual verification, second round (Result IV; Supplement Table S1's
caption; Supplement Table S4's last row):
- `code/dualverify2_r9.py` — complete dual re-derivation driver
  (checkpointed; regenerates every candidate from the archived
  pipeline, ellcard under PARI/GP 2.19.0, point-arithmetic order
  verification, ellsea on the near-boundary subset). Still running
  off this build; its partial output is `data/dualverify2-shard*.jsonl`
  with offline re-verification in `data/dualverify2-verified.jsonl`
  and the aggregate comparison in `data/dualverify2-summary.json`.
- `code/sample_r9.py` — the second-round stratified sample driver
  (design committed in its header; seed 20261105). Draw records:
  `data/sample_r9-shard*.jsonl`; point-arithmetic re-verification of
  every checked draw: `data/sample_r9-verified.jsonl` (13 order-bearing
  draws, all verified, zero disagreements; 21 further draws resolved
  as no-curve, consistent with the archived classification; 1 timeout
  recorded as its own stratum).
- `code/reverify_offline.py`, `code/aggregate_r9.py` — the offline
  re-verification and aggregation used for the records above.

## Cycle 2026-11-23 — S0 deposited outputs (records/cycle-2026-11-23/)

| S0 sub-limb | Recorded output | sha256 |
|---|---|---|
| (a) frozen permutation guard (100,000 replicates, seed 20261104) | `records/cycle-2026-11-23/permutation-guard.json` | `afb3c69c22d784636212ba025a4ae246caf0aed0fd1dbb0861d11e806be0b1a6` |
| (g) 15 crash-and-restart/staging configurations re-indexed from stored enumeration outcomes | `records/cycle-2026-11-23/reindex-g.json` | `0f92e998629a199c7c7752f9e1ae54e17ac34632e556af3843c8c78f7ffe8875` |
| (f) halved-clock B-163 grid over the 1997–98 priority windows (31,195,998 timestamps; no match) | `records/cycle-2026-11-23/b163-halved-grid.json` | `eee368c3e67e6c3babb342d5744ab72f2d5e4fecca568f86a9036b291e9a3a8b` |
| (e) root-family enumeration, P-256 prefix — PARTIAL output (candidates 1–83 of 1,842; sub-limb NOT COMPLETED, cost exceeds cap) carrying the candidate-81 positive result under the smaller-of-{r, p−r} routine | `records/cycle-2026-11-23/rootfamily-e-prefix-partial.json` | `e9da6851714839ebcc13ce9064e9e10a1c042a9bc5352ef8622b75fee4b18f72` |

<!-- 2026-11-23 (CF-05): data/round6_brainpool_count_results.json regenerated from the per-curve JSONL records (75/51/24/12/3 = 165 evaluated prior arrivals); the brainpool section of data/audit_cases_results.json is superseded (banner in the file; listing in records/SUPERSEDED-OUTPUTS.md). -->

- `data/addendum_batch1.json` sha256 (after the 2026-11-23 S3 stored-position-field edit): `297620a3d92310d7803cbde5305e1c72029b945c8a037cabc932d488a4ed3b4e`

## Cycle 2026-11-23 — lattice corroboration records (S6 / CF-11 / REG-CIC-3)

The 2026-11-14 lattice recovery set is deposited at `records/lattice-2026-11-14/`:

| File | sha256 |
|---|---|
| `records/lattice-2026-11-14/RESULTS.md` | `9b6b93e83e93f4eaf53c3cf676a1445c574854be866398827d0ee2163b0b2c77` |
| `records/lattice-2026-11-14/summary.json` | `8b9e8ff6c24ec7f3b0f84086169da3e451ef1311d5f8ff810159bfddbe1e5891` |
| `records/lattice-2026-11-14/lll_recovery_P192.json` | `43b91f297c7760196118736cddae46bf594094b52c73d5fff48bd02f092aaea6` |
| `records/lattice-2026-11-14/lll_recovery_P224.json` | `fc1c45e292e9fc229fdcfb18080721e381d862eea358cd23c6879e7e7dd8815e` |
| `records/lattice-2026-11-14/lll_recovery_P384.json` | `54cec15a04736f437960268b0946f9c7e43d7a2c6a6f7b156162c952cc60de1e` |
| `records/lattice-2026-11-14/lll_recovery_P521.json` | `48769bb08f167059cc9d12404a9d460ad40edcc8e4f9f78f9b689be2a937f03c` |
| `records/lattice-2026-11-14/lll_recovery_prime192v2.json` | `9ed11326923e649eb6a32b87ea4c754ef260c1639c7bf43016dad453f947cfca` |
| `records/lattice-2026-11-14/lll_recovery_prime192v3.json` | `221a0e14c7550a128ff8fa8ffaff50961b66dc08d24916bfe36a19f9a6985ac5` |
| `records/lattice-2026-11-14/lll_recovery_prime239v1.json` | `5671392bbba7c0fdd45495d20a57f2bfdc201eb3ff4de77b5562c6e6c575349c` |
| `records/lattice-2026-11-14/lll_recovery_prime239v2.json` | `76643ff54daa45ed4c0e2861fa2b00a40826ce40c8967798d2d08af7af7b7d27` |
| `records/lattice-2026-11-14/lll_recovery_prime239v3.json` | `07fd9cda87d7795ef9f675d29e35789ac9d38c428a40abdbae1db965eea08efa` |
| `records/lattice-2026-11-14/reg_cic_3_recovery.py` | `bee1573a89dcda99bf69fa0e3ae1aa5f0b624ca614e650d9e65e6130bd78a2ca` |
| `records/lattice-2026-11-14/lll_recovery_P-256_control.json` | `c537aa3b18145ec1aa279af92cd67385cbe9a039a9dd605371e81f37391ba513` |
| `records/lattice-2026-11-14/viability_pipeline.py` | `fdd6bdee74f6635b5e34d269383c60f5a2eeca8630601d7f701e72f90b229fcb` |

The deposited driver copy is path-repaired (sys.path → the deposited `viability_pipeline.py` beside it; TRACK → the track root); the source file in the track's battery records is untouched. Reproduction runs from a scratch copy of the directory; the deterministic fields (recovered timestamp, unique prefix position, initial state, walk-back steps, seed→b guard outcome) match the deposited records field-by-field; `recovery_seconds` is a wall-clock field and is excluded from the comparison.
