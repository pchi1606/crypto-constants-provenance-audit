# Test 33 — Preregistration-vs-report reconciliation (TDSC build)

Date: 2026-11-03. Preregistration: public deposit [deposit identifier anonymized for double-blind review; that deposit is superseded by the GitHub deposit of 2026-11-29]
(frozen 2026-10-17, two same-day amendment rounds from methods review,
all before any P-256 order was computed).
| Preregistered item | Reported status |
|---|---|
| Hypotheses (first-viable rule) | as-planned — refuted, reported as the pre-committed scoped negative |
| Both viability tiers | as-planned |
| 12-rule mundane battery + outcome table | as-planned — outcome "selection rule not explained by the documented criteria tested so far" applied verbatim |
| Compute caps (≈86 of 100 CPU-hours; B-163 grid under separate 80-hour cap) | as-planned, accounting in Scope and Limits |
| P-521 timeout retry at 30 min (vs frozen 300 s cap) | deviated-with-disclosure — logged as a deviation in Scope and Limits |
| primecert certificates, branch/planted-rule controls, enlarged spot check, twist checks, cross-version check | added-unregistered — labelled in the manuscript as post-registration corroboration changing no preregistered outcome |
| B-163 secondary search (primary parameterization) | as-planned; the halved-clock grid was run in the 2026-11-23 cycle (records/cycle-2026-11-23/b163-halved-grid.json); its sweep is reported under the separate 80 CPU hours cap, not independently recorded |
Every deviation is disclosed in the manuscript itself, not only here.

Verdict: PASS

## Addendum 2026-11-04 (expansion amendment)
Expansion executed under a dated amendment frozen before any new run
(expansion/AMENDMENT-2026-11-04.md): case screening + audits (Brainpool, SHA-256; secp256k1/
Curve448 partial; Dual_EC/Blowfish screened out; other NIST curves excluded as non-independent),
mundane-alternative extensions E3, premise corroboration E4 (initially PARTIAL; upgraded to
CORROBORATED by the validated lattice recovery, expansion/lll_recovery2_results.json).
Deviations logged in expansion/RESULTS.md (1997×n≤2500 uniqueness scan not run — superseded in
substance by the exact lattice recovery of t and both candidate positions; Curve448 minimality
not computed — no PARI/GP; Brainpool EBP document not fetchable — A/B resolved as a
record-inconsistency finding instead).


## Package contents itemization (added 2026-11-24, CiC v6 cycle, step-2b cure)
The manuscript's Data and Code Availability statement itemizes the package's contents in this record. The deposit package (deposit-package-v5/) contains the following files:

- `./CLAIM-TO-TEST-MAP.md`
- `./CURE-RECORDS-PENDING.md`
- `./MANIFEST-SHA256.txt`
- `./README-EVIDENCE-MAP.md`
- `./reproduce.sh`
- `./verify.py`
- `./code/aggregate_r9.py`
- `./code/audit_cases.py`
- `./code/audit_screen_mundane_corrob.py`
- `./code/cert_lookup.py`
- `./code/dualverify2_r9.py`
- `./code/lll_recovery.py`
- `./code/lll_recovery2.py`
- `./code/lll_recovery_876_run.py`
- `./code/make_viable_manifest.py`
- `./code/reverify_offline.py`
- `./code/round5_analyses.py`
- `./code/round6_brainpool_aggregate.py`
- `./code/round6_brainpool_count_driver.py`
- `./code/round6_brainpool_count_one.py`
- `./code/round6_brainpool_replay_sim.py`
- `./code/round6_p3_familywise.py`
- `./code/s1_sign_check.py`
- `./code/sample_r9.py`
- `./code/brainpool_recheck/ADJUDICATION-brainpool-countercheck.md`
- `./code/brainpool_recheck/brainpool_all_curves_results.json`
- `./code/brainpool_recheck/brainpool_all_curves_search.py`
- `./code/brainpool_recheck/brainpool_b_gap_check.json`
- `./code/brainpool_recheck/brainpool_stream_search.py`
- `./code/brainpool_recheck/brainpool_stream_search_results.json`
- `./data/addendum_batch1.json`
- `./data/addendum_fix5b.json`
- `./data/audit_cases_results.json`
- `./data/battery_results.json`
- `./data/boundary_controls.py`
- `./data/boundary_controls_results.json`
- `./data/brainpool_ab_all_curves.json`
- `./data/brainpool_per_curve_table.json`
- `./data/brainpool_stream_hypotheses.json`
- `./data/derived_quantity_results.json`
- `./data/derived_quantity_sensitivity.py`
- `./data/dualverify2-shard0.jsonl`
- `./data/dualverify2-shard1.jsonl`
- `./data/dualverify2-shard2.jsonl`
- `./data/dualverify2-summary.json`
- `./data/dualverify2-verified.jsonl`
- `./data/lll_recovery2_results.json`
- `./data/lll_recovery_876.json`
- `./data/lll_recovery_results.json`
- `./data/planted_rule_control.py`
- `./data/planted_rule_control_results.json`
- `./data/primecerts.json`
- `./data/round5_analyses_results.json`
- `./data/round6_brainpool_count_160.jsonl`
- `./data/round6_brainpool_count_192.jsonl`
- `./data/round6_brainpool_count_224.jsonl`
- `./data/round6_brainpool_count_256.jsonl`
- `./data/round6_brainpool_count_320.jsonl`
- `./data/round6_brainpool_count_results.json`
- `./data/round6_brainpool_replay_sim_results.json`
- `./data/round6_p3_familywise_results.json`
- `./data/sample_r9-shard0.jsonl`
- `./data/sample_r9-shard1.jsonl`
- `./data/sample_r9-shard2.jsonl`
- `./data/sample_r9-verified.jsonl`
- `./data/screen_mundane_corrob_results.json`
- `./data/sk16_order78_check.py`
- `./data/sk16_order78_results.json`
- `./data/spotcheck_enlarged.py`
- `./data/spotcheck_enlarged_results.json`
- `./data/spotcheck_nonviable_results.json`
- `./data/spotcheck_resume.py`
- `./README.md` — deposit note added at the 2026-11-29 deposit (not part of the assembled review package).
- `./data/synthetic_controls_results.json`
- `./data/twist_sensitivity.py`
- `./data/twist_sensitivity_results.json`
- `./data/twist_sensitivity_results_v2.json`
- `./data/twist_sensitivity_v2.py`
- `./data/viable_set_manifest.json`
- `./records/CORRECTION-RECORD-brainpool.md`
- `./records/EXPANSION-AMENDMENT-2026-11-04.md`
- `./records/EXPANSION-RESULTS.md`
- `./records/FRAME-AND-GRID-RECORD-2026-11-05.md`
- `./records/PREREGISTRATION-RECONCILIATION.md`
- `./records/PREREGISTRATION.md`
- `./records/SUPERSEDED-OUTPUTS.md`
- `./records/cycle-2026-11-23/b163-halved-grid.json`
- `./records/cycle-2026-11-23/permutation-guard.json`
- `./records/cycle-2026-11-23/reindex-g.json`
- `./records/cycle-2026-11-23/rootfamily-e-prefix-partial.json`
- `./records/lattice-2026-11-14/RESULTS.md`
- `./records/lattice-2026-11-14/lll_recovery_P-256_control.json`
- `./records/lattice-2026-11-14/lll_recovery_P192.json`
- `./records/lattice-2026-11-14/lll_recovery_P224.json`
- `./records/lattice-2026-11-14/lll_recovery_P384.json`
- `./records/lattice-2026-11-14/lll_recovery_P521.json`
- `./records/lattice-2026-11-14/lll_recovery_prime192v2.json`
- `./records/lattice-2026-11-14/lll_recovery_prime192v3.json`
- `./records/lattice-2026-11-14/lll_recovery_prime239v1.json`
- `./records/lattice-2026-11-14/lll_recovery_prime239v2.json`
- `./records/lattice-2026-11-14/lll_recovery_prime239v3.json`
- `./records/lattice-2026-11-14/reg_cic_3_recovery.py`
- `./records/lattice-2026-11-14/summary.json`
- `./records/lattice-2026-11-14/viability_pipeline.py`

The sha256 manifest (MANIFEST-SHA256.txt) lists every file above except itself.
