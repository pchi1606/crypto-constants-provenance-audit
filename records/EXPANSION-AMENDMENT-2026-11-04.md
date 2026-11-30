# Expansion amendment — frozen 2026-11-04 (BEFORE any expansion run)

**Authority:** the author's standing instruction of 2026-11-04 (name withheld for double-blind review)
"Expand crypto paper to multiple cases" (16:11 CST). Target venue unchanged: IEEE TDSC.
**Base build:** manuscript/paper.pdf SHA-256 e3f1d2dd… (9 pp, r7). His Word edits on
paper-tdsc.docx are NOT confirmed merged → all manuscript changes from this amendment
are staged as MERGE NOTES (MERGE_NOTES discipline); his source is never overwritten.
**Trigger:** fresh full-text panel 2026-11-04, unanimous desk-reject (Groq gpt-oss-20b
3.5/8, Groq gpt-oss-120b 3/8, in-house 2.5/8; Gemini not-run 429) on structural scope.

## Frozen protocol (committed before results)

### E1. Case screening (documented accept/reject per candidate, primary sources only)
Candidates: Brainpool (RFC 5639), secp256k1 (SEC 2), Curve448/Ed448 (RFC 7748/8032),
Dual_EC_DRBG (SP 800-90), SHA-2 constants (FIPS 180-4), Blowfish pi digits (Schneier 1994).
Acceptance rule: a case is AUDITED end-to-end iff (a) a documented generation procedure
and its published inputs exist in the public record, (b) the procedure is recomputable
with the tools in this environment (pure Python + sympy/mpmath; NO PARI/GP available),
and (c) the audit can reach a verdict (pipeline reproduces the published constants /
does not; selection structure present / absent). Cases failing (a)–(c) are SCREENED
with the reason recorded; a screened case is not silently dropped.
The other NIST prime curves share P-256's generator family and are NOT independent
cases (pre-committed exclusion, stated in the panel forecast).

### E2. Audit protocol per accepted case (same as the P-256 audit, mapped)
1. Reconstruct the documented generation from the primary specification only.
2. Recompute the published constants from the documented inputs; byte/value-exact
   comparison against the published standard (the case's "pipeline verdict").
3. Selection structure: state whether the procedure contains a candidate stream with
   skips (P-256-type exposure) or is closed-form/first-output (no selection room), and
   test any documented selection step that exists.
4. Record: inputs used, code, outputs, verdict. Negative or partial outcomes are
   reported as-is; no case is re-screened after its result is known.

### E3. Mundane alternatives for the P-256 skip (stored data; battery_results.json)
Frozen test set, computed from the archived enumeration (viable lists per run):
- M1 Batch-then-pick grid: batch sizes B ∈ {8,16,32,64,128,256,512,1024,2048} over
  stream positions; within-batch rules {first viable, last viable, lex-min seed,
  lex-max seed} where seed data exist, else {first,last} viable. A (B,rule) explains
  the data only if it reproduces the published pick in all 10 evaluable runs.
- M2 Ordinal/restart rule: published candidate's ordinal position in each run's
  viable list; a universal ordinal rule (k-th viable, same k all runs) is tested;
  per-run free restart offsets are declared vacuous by construction (bound, not test).
- M3 Per-seed separate invocation: for each NIST prime run with a committed session
  timestamp t (from the frozen analysis record), search t' ∈ [t−7d, t+7d] for
  candidate_seed(t',1) == published seed (verify.py parameterization). Also locate
  candidate 876's seed as an n=1 output in the same window. Outcomes reported per run.
- M4 Primality-implementation panel: skipped-viable prime factors (primecerts.json,
  139 distinct values) under era-weak tests: Fermat base 2 on q, Fermat base 2 on
  N=h·q for h>1 rows (from battery viable lists where N is recoverable), Miller–Rabin
  bases {2}, {2,3}, first-5-primes. A test "explains a skip" only if it rejects a
  truly-prime q. (Pre-committed expectation: none can; the arm bounds the buggy-test
  route to nonstandard/timeout, as the paper already states.)
- M5 Valsorda second criterion: NOT testable (unreported in checkable form — bound
  restated); instead compute the 876-vs-1842 discriminator table over archived fields
  (bit-lengths, cofactor, twist status from twist_sensitivity_results, battery picks)
  and report which simple quantities do/don't separate them.

### E4. Premise corroboration (independent of Anthropic's code)
Fresh pure-Python re-implementation from primary sources only: POSIX lrand48 LCG
parameters (public spec), FIPS 186-2 published P-256 seed (primary standard), the
archived (t, n) anchor pairs as *claims to be checked*, not as inputs to generation.
Checks: candidate_seed(t,1842) == FIPS seed; candidate_seed(t,876) == the seed
archived in the manuscript footnote; uniqueness scan: no other (t',n') with
t' in the 1997 calendar year, n' ≤ 2500 reproduces the FIPS seed (report scan size).
Pre-committed verdict scale: anchors reproducing = indexing corroborated downstream;
the timestamp *recovery* itself has no non-Anthropic source and will be reported
uncorroborated regardless of outcome.

### E5. Reporting
All results land in expansion/ as JSON + a RESULTS.md written after runs complete.
Manuscript consequences are staged ONLY as expansion/MERGE-NOTES-expansion-2026-11-04.md.
Battery re-run + fresh test-40/test-23b panel run on the staged package (base build +
merge notes + expansion results), labelled exactly that way — no rebuilt manuscript
exists until his Word edits merge.
