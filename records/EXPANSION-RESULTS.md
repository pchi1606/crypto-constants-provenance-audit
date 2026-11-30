# Expansion results — 2026-11-04 (under AMENDMENT-2026-11-04, frozen before runs)

Code: `audit_cases.py`, `audit_screen_mundane_corrob.py`. Outputs:
`audit_cases_results.json`, `screen_mundane_corrob_results.json`.

## E1/E2 Case screening and audits

**AUDITED — Brainpool (RFC 5639, TeleTrust/BSI; different body, era, generator).**
Complete published record (procedure + seeds in the standard itself).
- Seed provenance: all 7 prime-generation seeds reproduce exactly as successive
  160-bit substrings of floor(π·2^1120); all 7 curve seeds likewise from
  floor(e·2^1120). (mpmath, 500 dps.)
- Prime pipeline (A.1): all 7 field primes (160–512 bits) reproduce exactly
  from their seeds under find_integer + smallest prime ≥ c with p ≡ 3 (mod 4);
  seed increments needed: 0 for six curves, 1 for P-384. **7/7 exact.**
- Curve pipeline (A.2): **NOT REPRODUCED under a literal reading of the RFC.**
  Computed A/B for brainpoolP256r1 do not match the published values; no SHA-1
  block of the seed chain (increments 0–59; ASCII-hex, little-endian, and
  double-hash variants) appears in the published A‖B. The RFC defers the
  "comprehensive description" to the EBP document, which is not the RFC text.
  Recorded as an audit finding about the RFC's self-containedness — the
  generation story as published in RFC 5639 alone does not regenerate A/B/G.
- Selection structure: the documented procedure is a deterministic
  first-passing-candidate search (seed increments only on stated failures) —
  the closed form whose absence in the NIST record is the P-256 paper's subject.

**AUDITED — SHA-256/SHA-224 constants (FIPS 180-4; different body, closed-form NUMS).**
All 8 initial hash values reproduce exactly as the first 32 bits of the
fractional parts of √p for the first 8 primes; all 64 round constants likewise
from ∛p for the first 64 primes. **8/8 and 64/64 exact.** Selection structure:
none — closed-form, no candidate stream, no selection room. This is the
control case: a provenance claim of exactly the auditable-by-construction form.

**PARTIAL — secp256k1 (SEC 2).** Prime-form identity (977 = 2^9+2^8+2^7+2^6+2^4+1)
verified; p and q prime; G on curve; q·G = O (G of full prime order). Screened,
not counted: SEC 2 documents no generation procedure or seed for G — no
candidate stream or selection step exists in the record to audit.

**PARTIAL — Curve448/Ed448 (RFC 7748/8032).** p = 2^448 − 2^224 − 1 prime
verified; base u = 5 on the curve verified. Screened, not counted: re-auditing
the minimality of A = 156326 needs a curve-order computation per candidate
coefficient (Schoof-class); no PARI/GP in this environment.

**SCREENED OUT — Dual_EC_DRBG.** No generation record for Q exists in
SP 800-90; there is no auditable provenance claim of the required form. The
limiting case: the method cannot reach a constant whose record was never made.

**SCREENED OUT — Blowfish (environment).** Pi-digit claim auditable in
principle (and the π stream itself was verified via Brainpool), but the full
published tables were not available from a primary source in this environment;
no word-by-word comparison run.

## E3 Mundane alternatives (stored enumeration, all 10 runs)

- **M2 Ordinal/restart:** published candidate's ordinal in its run's viable
  list: 9, 58, 13, 14, 21, 39, 29, 4, 2, 10 — all distinct. A universal
  k-th-viable / fixed-restart-ordinal rule is REFUTED. Per-run free restart
  offsets are vacuous by construction (bound, as committed).
- **M1 Batch-then-pick grid (36 (B,rule) combos):** mechanical matches at
  10/10 for last-viable-in-batch at every B — adjudicated a TAUTOLOGY (the
  prefix ends at the published candidate), same class as the reverse rule;
  B=8 first-viable-in-batch also matches 10/10 as a pattern but is not a
  mechanism (it does not explain the wholesale rejection of earlier batches).
  Batch-then-pick stays in the heterogeneous class with its tautological
  sub-case closed. See `batch_adjudication` in the results JSON.
- **M3 Per-seed separate invocation (new, P-256):** neither the published
  seed nor candidate 876's seed occurs as the n=1 (first) candidate of any
  lrand48 invocation seeded in t ± 7 days (1,209,601 timestamps searched).
  Per-seed invocation gains no support in this window for P-256; it remains
  a process model invisible to a single-run audit in general.
- **M4 Primality panel:** all 139 certified prime factors are prime (sympy)
  and pass Fermat base-2, MR{2}, MR{2,3}, MR{2,3,5,7,11} — no era-plausible
  correct test rejects any of them. The buggy-test route is bounded to
  nonstandard/timeout/unfinished, exactly as the paper states; the composite-N
  variant is the strict-tier filter already in the paper.
- **M5 Valsorda second criterion:** NOT TESTABLE (unreported in checkable
  form — bound restated). Discriminator table: 876 and 1,842 agree on every
  archived axis (prime order, h=1, 256-bit N, pass the reported bit-length
  rule, twist checks archived). No archived quantity separates them.
- **Race model:** NOT RUN — per-candidate evaluation costs were never
  recorded; cannot be simulated. Bound restated (unchanged from the paper).

## E4 Premise corroboration (fresh implementation, primary inputs only)

(t, 876) and (t, 1,842) regenerate byte-exactly from the public lrand48
specification and the manuscript's archived values, in code written for this
amendment (not Anthropic's). The timestamp *recovery* itself has no source
independent of Anthropic's report: **outcome PARTIAL — downstream indexing
corroborated, recovery uncorroborated**, the bound the paper already states.
Deviation recorded: the amendment's full 1997 × n≤2500 uniqueness scan was
not run (pure-Python compute bound, ~10^11 LCG steps); the ±7-day n=1 scan
above and the paper's 2^−160 coincidence argument are carried instead.

## What this does to the paper's claims (for the merge notes)

The single-case charge is answered in kind: the same audit protocol now has
verdicts on two further independent provenance claims (Brainpool: pipeline
reproduces where the record is complete — and exposes one place, RFC A.2,
where the record is not self-contained; SHA-2: closed-form NUMS, exact).
The P-256 selection itself remains unexplained; no mundane alternative
tested here closes it, and three (race, Valsorda-2, heterogeneous process)
remain bounded-untestable. The negative result stands, now as one cell of a
three-case comparison instead of a lone case.

## ADDENDUM 2 (round-3 fix round, 2026-11-04 evening)

**Brainpool A/B — overlap inconsistency finding (P256r1, verified from RFC 5639 §3.4 primary text).** The published B's first 88 bits equal the published A's last 88 bits (`26DC5C6CE94A4B44F330B5D9`). Under the RFC A.2 procedure (separate find_integer_2 calls on seed-updated seeds) A and B are independent-looking hash outputs; an 88-bit shared substring has probability ~2^-88. Neither A nor B occurs at any offset in the documented seed's SHA-1 stream (exhaustive window search, 255/256-bit windows), and the EBP comprehensive document could not be fetched in this environment. Scoped finding: **the published constants are inconsistent with the generation procedure as documented in RFC 5639 A.2** — a provenance-record inconsistency, precisely bounded; no claim about the curves' security. (Other curves' A/B pairs not tested for the overlap.)

**Premise corroboration — UPGRADED TO CORROBORATED (independent lattice recovery).** A hidden-number-problem lattice attack (sympy LLL, Kannan embedding) was implemented and VALIDATED on a synthetic seed (known t=880,000,000, n=25: state recovered, walk-back lands on (t<<16)|0x330E exactly). Applied to primary inputs only: (i) from the FIPS-published P-256 seed bytes alone, the recovered state walks back 36,821 LCG steps to initial state 0x33F507E2330E = (871696354<<16)|0x330E — Anthropic's timestamp recovered independently, byte-exact; (ii) from candidate 876's seed (as recorded in the manuscript), recovery + 17,501-step walk-back lands on the SAME initial state, independently placing that seed at stream position 876 of the same stream. E4 outcome is therefore revised: **recovery CORROBORATED** (the published seed's position and the timestamp need no Anthropic input; candidate 876's position is proven given its seed string, whose provenance is the study's archived record of Anthropic's enumeration). Code: `expansion/lll_recovery2.py`; results: `expansion/lll_recovery2_results.json`, `expansion/lll_recovery_876.json`. The earlier aborted attempt (`lll_recovery_results.json`) is superseded; its basis-weight error was diagnosed (z0 coordinate overweighted) and the construction membership-verified against the known synthetic solution before use.

## ADDENDUM 3 (round-4 fix round)
- ERROR CORRECTED (caught by round-4 seat): the P256r1 A/B overlap is 24 hex digits = 96 bits, not 88 bits as stated in Addendum 2 and the merged copy v1. The 2^-88 probability framing is WITHDRAWN: with a verified parser (checked against hand-read RFC values), overlaps are 96 bits (P256r1), 64 bits (P384r1), 352 bits (P512r1) — strides 160/320/160 bits, exact hash-block multiples, consistent with single-stream windows; five natural stream candidates tested, none contains A or B (brainpool_stream_hypotheses.json). A-value non-reproduction under find_integer_2 now verified for ALL SEVEN curves (brainpool_ab_all_curves.json). Finding restated accordingly in merged copy v2.
- Candidate-876 lattice recovery now reproducible from a deposited script (lll_recovery_876_run.py; result identical).
- Buggy diagnostic files (brainpool_all_curves_diag.json, brainpool_stream_offsets.json — products of a faulty parser) REMOVED, replaced by the verified-parser outputs above.
- Merged copy v2: Scope premise passage rewritten (per-candidate lattice scope), abstract qualified (876 conditional; SHA-256 counts spelled out; six artifacts; canonical four untested alternatives), conclusion carries the untested-families bound at equal prominence, table taxonomy fixed (NOT AUDITED vs PARTIAL), compute accounting restated, bibliography fixed (RFC 8032 split; EBP cited as not consulted; Boneh–Venkatesan added).

---

## ⚠ CORRECTION (2026-11-04, CiC fix loop — Result V is WRONG)
The Brainpool audit recorded in §5 above is REFUTED by in-house
recomputation. The published A and B DO occur in the documented seed
stream: brainpoolP256r1 A at seed increment 1,941 and B at 1,942 under
RFC 5639 A.2's find_integer_2 — and likewise for all seven curves
(offsets 282/285, 1254/1255, 1344/1347, 1941/1942, 2222/2227, 5653/5655,
1871/1872), with G reproducing at the next seed for every curve. The
original audit implemented only A.2 steps 1–8, capped its A search at
50 increments and its B search at increments 0–60, and never searched
the stream for the published values; the procedure's step-9 restarts
consume ~10^3 seeds before the published pair. The A/B overlap is the
mechanically predicted consequence of the consecutive-seed expansion
(shared SHA-1 block), not an anomaly. Brainpool is a COMPLETE
reproduction. Full record:
battery/cic-2026-11-04/adjudication/ADJUDICATION-brainpool-countercheck.md
