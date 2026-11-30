# Superseded outputs — retained for the record, do not cite

One archived analysis file predates the round-6 recalibration. It is
retained unedited (frozen outputs are never rewritten) and labelled
here so no reader mistakes its stale fields for current results.

## `data/round5_analyses_results.json` — PARTIALLY SUPERSEDED

Superseded fields (round 5 → round 6):

- `P_stride3p0_ge_1_exact = 0.7735819471848009` — this was the
  full-pattern value (the probability that a rule whose pick pattern
  covers all ten runs reaches ≥ 1 match), printed against the
  stride-3 phase-0 rule, whose own pick pattern excludes P-521. The
  rule's correct pattern-exact tail is **0.5471638943696019**, in
  `data/round6_p3_familywise_results.json` (field
  `per_rule_exact.R4_stride3_phase0.P_ge_1`). Note: 0.7735819471848009
  remains the correct `P_ge_1` for the rules whose pattern does cover
  all ten runs; only its attachment to stride-3 phase-0 was wrong.
- The round-5 permutation null (100,000-replicate Monte Carlo, seed
  20261104) — superseded by the round-6 exact per-rule tails plus the
  joint Monte Carlo family-wise calibration (1,000,000 replicates,
  pinned seed 20261105) in `data/round6_p3_familywise_results.json`.
- The round-5 all-ten chance bound (6.6×10⁻¹¹ over a 12-rule family)
  — superseded by the round-6 bound over the 11 candidate
  explanations (tautology excluded): ≈ 4.43×10⁻¹¹ (conservatively,
  at most 4.5×10⁻¹¹).

Fields of the round-5 file that still stand: the stochastic-rejection
arm's negative-binomial tail (2.8×10⁻⁴⁵) and the permutation
safeguard's executed result, both carried into the manuscript
unchanged.

The evidence PDF circulated to reviewers in round 6 prints the
round-5 file's contents under a "Round-5 analysis headlines
(archived)" heading; the round-7 regeneration of that PDF labels
that section SUPERSEDED and points here.

## `data/audit_cases_results.json` — brainpool section SUPERSEDED (2026-11-23, CF-05)

The `brainpool` section's `p256r1_pipeline` entry ("A/B/G recorded NOT
REPRODUCED under the RFC-literal procedure") is the withdrawn
RFC-literal result: it records an early reproduction attempt under a
literal reading of RFC 5639 A.2, superseded by the corrected Brainpool
reproduction (the article's Result V rests on
`data/brainpool_ab_all_curves.json`, `data/brainpool_per_curve_table.json`
and the round-6 replay/count records). The section is banner-marked in
the file itself (`brainpool._superseded_banner`, with a top-level
`_superseded_note`). The `sha256` section of the file is not superseded.
