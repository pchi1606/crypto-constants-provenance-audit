# Claim-to-test map — what each verification route does and does not establish

This map states, per headline claim, exactly which artifact surface
supports it and which class of check that surface is. Four classes:

- **(a) Rerun in seconds** — `bash reproduce.sh` (pure Python 3, no
  PARI/GP). Scope, stated plainly: `verify.py` is a consistency checker of the frozen records (compares stored headline fields; recomputes no curve order) — it checks the frozen JSON
  records for consistency on the P-256 headline facts (candidates
  876/1,842: primality-panel outcomes, bit length, cofactor, the
  stored position fields, the documented FIPS 186-2 value match, and
  the recorded `ellcard`/`ellsea` agreement flags) and compares the
  stored binary-curve calibration records. It does **not** recompute the enumeration, the
  family-wise calibration, or the Brainpool replay.
- **(b) Certificate verification** — `data/primecerts.json`: 139 ECPP
  primality certificates for the distinct prime factors of the viable
  candidates' orders, independently re-verifiable in PARI/GP
  (`primecert`) in minutes. Certificates establish the primality of
  each recorded `q`; that `q` is the curve's order rests on the
  recorded dual-algorithm agreement (class (c) records).
- **(c) Frozen outputs with a regeneration route** — the output file
  is archived; the generating code is in `code/`; regeneration is
  possible at the stated cost. The frozen output, not a rerun, is
  what the manuscript's numbers rest on.
- **(d) Not reproducible from surviving records** — stated as a bound
  on the audit, in the manuscript and here.

| Claim | Class | Surface |
|---|---|---|
| Candidate 876 is viable (prime order, h = 1, strict tier) and precedes the published candidate 1,842 | (a) consistency + (b) certificate for its order's prime factor + (c) frozen enumeration record | `verify.py`; `data/primecerts.json`; `data/battery_results.json`; `data/viable_set_manifest.json` (199 viable rows) |
| The seed-to-curve pipeline reproduces the published curves byte-for-byte (all ten runs) | (c) | frozen records in `data/battery_results.json` (`transcription`); pipeline code as archived with the track's records |
| No non-tautological universal deterministic rule reproduces all ten published selections; best partial match 2 of 10 | (c), cheap: pure Python over the frozen record, minutes | `code/round6_p3_familywise.py` reads `data/battery_results.json`; per-rule picks/matches are in that file; the viable sets are in `data/viable_set_manifest.json` |
| Partial matches are chance-consistent: family-wise P(best ≥ 2) = 0.953, E[best] = 2.60; all-ten union bound ≈ 4.43×10⁻¹¹ | (c), cheap: same script (exact per-rule tails + joint Monte Carlo, 1,000,000 replicates, pinned seed 20261105) | `data/round6_p3_familywise_results.json` |
| Stochastic rejection at rate 1/2 refuted (pooled tail 2.8×10⁻⁴⁵) | (c) frozen output of the revision analyses | `data/round5_analyses_results.json` (the stochastic arm's tail; see SUPERSEDED note for the fields of that file that do **not** stand) + the round-6 calibration above |
| Lattice recovery corroborates the P-256 stream timestamp and candidate positions (36,821 / 17,501 walk-back steps) | (c) | `code/lll_recovery2.py`, `code/lll_recovery_876_run.py`; `data/lll_recovery2_results.json`, `data/lll_recovery_876.json` (Python + sympy; minutes–hours) |
| Brainpool: all seven curves' constants reproduce (component-level: constants recompute at documented offsets; step-9 class-number condition evaluated for no candidate; group orders counted for one of seven curves; selection path verified for the evaluated arrivals (165 of 3,658 prior arrivals); the tuple score is incomplete on the evaluation-log component); ordered replay of A.2 steps 1–8 terminates at the published pairs | (c) | `code/round6_brainpool_replay_sim.py` + count drivers; `data/round6_brainpool_replay_sim_results.json`, `data/brainpool_ab_all_curves.json` (PARI/GP point counts; hours) |
| Brainpool P160r1: all 75 prior step-9 arrivals rejected on composite group order; published pair passes | (c) | `code/round6_brainpool_count_one.py` / `count_driver`; `data/round6_brainpool_count_results.json` |
| SHA-256 constants reproduce (closed-form control) | (c), cheap | `data/audit_cases_results.json` via `code/audit_cases.py` |
| The 1997 process's per-candidate evaluation costs/timings (race family) | **(d)** | The 1997 evaluation log does not survive; no artifact surface can decide the wall-clock race family. The manuscript carries it as untestable. |
| Per-candidate classifications of all 31,625 enumerated candidates | **(d) as a file; (c) as a regeneration** | No per-candidate file for all 31,625 exists. What ships: the viable-set manifest (199 rows, the candidates every headline claim quantifies over), the battery's per-run outcomes, the certificates, and the spot-check records. The bulk non-viable orders are `ellcard`-only, cross-validated by a 312-draw stratified `ellsea` spot check with zero disagreements. Full regeneration = re-running the enumeration pipeline under the frozen protocol's parameters and caps (battery total ≈ 86 CPU-hours across replay, enumeration, and battery). |

## Cycle 2026-11-23 — S0 deposited outputs (records/cycle-2026-11-23/)

| S0 sub-limb | Class | Surface |
|---|---|---|
| (a) frozen permutation guard (100,000 replicates, seed 20261104) executed; values agree value-by-value with the deposited round-5 calibration | (c) | `records/cycle-2026-11-23/permutation-guard.json` — sha256 `afb3c69c22d784636212ba025a4ae246caf0aed0fd1dbb0861d11e806be0b1a6` |
| (g) 15 crash-and-restart/staging configurations executed as a re-indexing of the stored enumeration outcomes; no configuration reproduces all ten published selections | (c) | `records/cycle-2026-11-23/reindex-g.json` — sha256 `0f92e998629a199c7c7752f9e1ae54e17ac34632e556af3843c8c78f7ffe8875` |
| (f) halved-clock B-163 grid over the 1997–98 priority windows executed (31,195,998 timestamps, 15,598,001 distinct halved streams, positions 1–200, no match) | (c) | `records/cycle-2026-11-23/b163-halved-grid.json` — sha256 `eee368c3e67e6c3babb342d5744ab72f2d5e4fecca568f86a9036b291e9a3a8b` |
| (e) root-family enumeration, P-256 prefix — PARTIAL output (candidates 1–83 of 1,842; sub-limb NOT COMPLETED, cost exceeds cap): candidate 81 is strict-viable under the smaller-of-{r, p−r} routine (prime order, h = 1, embedding degree > 20) and precedes candidate 876 | (c) | `records/cycle-2026-11-23/rootfamily-e-prefix-partial.json` — sha256 `e9da6851714839ebcc13ce9064e9e10a1c042a9bc5352ef8622b75fee4b18f72` |

<!-- 2026-11-23 (CF-05): data/round6_brainpool_count_results.json regenerated from the per-curve JSONL records (75/51/24/12/3 = 165 evaluated prior arrivals); the brainpool section of data/audit_cases_results.json is superseded (banner in the file; listing in records/SUPERSEDED-OUTPUTS.md). -->

- `data/addendum_batch1.json` sha256 (after the 2026-11-23 S3 stored-position-field edit): `297620a3d92310d7803cbde5305e1c72029b945c8a037cabc932d488a4ed3b4e`

## Cycle 2026-11-23 — lattice corroboration records (S6 / CF-11 / REG-CIC-3)

Deposited at `records/lattice-2026-11-14/` (RESULTS.md, summary.json, nine per-run JSONs, `reg_cic_3_recovery.py` path-repaired copy, `viability_pipeline.py`, `lll_recovery_P-256_control.json`); sha256 hashes are entered in README-EVIDENCE-MAP.md's S6 table. The nine non-P-256 runs' stream premises rest on this per-run lattice recovery, not on Anthropic's reconstruction alone.
