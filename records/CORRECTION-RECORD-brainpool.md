# Adjudication — Perplexity CiC seat Brainpool countercheck vs Result V
Battery test 23 counter-claim clause (r8.2). Date: 2026-11-04 (CST).
Claim under adjudication: Perplexity Pro seat (CiC Test 40, session
fb6a40ab-d67d-4bcb-8a21-e03409e0c292), item R01: the manuscript's Result V
statement that the published brainpoolP256r1 A and B "do not reproduce"
and that "neither value occurs anywhere in the documented seed's SHA-1
stream" is contradicted by direct computation — A occurs at seed
increment 1,941 and B at increment 1,942 under RFC 5639's own expansion.

## Verdict: THE COUNTERCHECK IS CORRECT. Result V is WRONG and is withdrawn.

The error is ours: a search-scope error. The original expansion audit
implemented only steps 1–8 of RFC 5639 A.2 (the cheap predicates), capped
its A search at 50 seed increments, checked B occurrence only at
increments 0–60, and never searched the seed stream for occurrence of the
published values at all. The documented procedure's step 9 (check the
candidate curve against all security requirements; on failure return to
step 1 with the seed incremented) consumes on the order of 10^3 seeds
before the published pair, so a ≤60-increment window cannot see it. The
audit additionally read the A/B suffix–prefix overlap as an anomaly "the
documented procedure does not predict"; the overlap is in fact a
mechanical consequence of the documented consecutive-seed expansion (see
below) and was a positive indicator of the true generation path, read
backwards.

## Evidence (all recomputed in-house, from primary sources)

Implementation: independent, written from the RFC 5639 text fetched
2026-11-04 from rfc-editor.org. find_integer_2(s): v = floor((L−1)/160);
w = L − 160v − 1; h_0 = the w rightmost bits of SHA-1(s);
h_i = SHA-1(s+i) for i = 1..v; x = h_0 ‖ h_1 ‖ … ‖ h_v.
For L = 256: v = 1, w = 95, F(s) = (SHA1(s) mod 2^95)·2^160 + SHA1(s+1).
Scripts: `brainpool_stream_search.py`, `brainpool_all_curves_search.py`
(this folder); results JSONs alongside.

Errata disposition (rfc-editor.org/errata/rfc5639, fetched 2026-11-04):
six verified errata. Only one touches A.2: #2082 (Technical) deletes the
redundant step "Convert h to an integer A" and renumbers — no arithmetic
change. #2071 corrects the printed decimal p_320 (last digit 8→7);
#2083, #2084, #4701, #5075 are editorial. No erratum changes the
find_integer_2 expansion, the seed values, or the A.2 loop structure.
The implementation above is the errata-corrected text.

### P-256 (the counterchecked curve)
- find_integer_2(Seed_ab_256 + 1941) = published A
  (seed 757F5958490CFD47D7C19BB42158D9554F7B4E51), and
  find_integer_2(Seed_ab_256 + 1942) = published B — exactly Perplexity's
  offsets and seeds.
- A.2 predicates at the pair: −3 = A·Z⁴ solvable (step 3) ✓;
  B is a non-square mod p (step 7) ✓; 4A³ + 27B² ≠ 0 (step 8) ✓.
- Base point: k = find_integer_2 at seed offset 1943; P = smallest-x
  point on E (x = 1); k·P = published G (both coordinates, up to the
  step-12 sign choice). G reproduces.
- Overlap: A mod 2^96 = B >> 160 = 26DC5C6CE94A4B44F330B5D9 exactly.
  Mechanism: A's low 160 bits are SHA-1(s+1942); B's top 95 bits are
  SHA-1(s+1942) mod 2^95; bit 95 of that hash is 0, giving the 96-bit
  displayed overlap. No unidentified stream exists or is needed.
- Control: steps 1–8 alone (our original truncated reading) stop at
  A-offset 0 / B-offset 1 with values ≠ published — reproducing the
  original audit's negative and locating its cause: the missing step 9.

### All seven curves (stream offsets of published A and B; B-gap check)
| Curve | A offset | B offset | Intermediate B candidates | G reproduces |
|---|---|---|---|---|
| P160r1 | 282 | 285 | 2, both squares mod p (step-7 skips) | yes |
| P192r1 | 1254 | 1255 | — | yes |
| P224r1 | 1344 | 1347 | 2, both squares mod p | yes |
| P256r1 | 1941 | 1942 | — | yes |
| P320r1 | 2222 | 2227 | 4, all squares mod p | yes |
| P384r1 | 5653 | 5655 | 1, square mod p | yes |
| P512r1 | 1871 | 1872 | — | yes |
For every curve: A satisfies the step-3 quartic condition, B is a
non-square, the discriminant is nonzero, G lies on the published curve,
q·G = O, and G = k·P with k taken at the seed immediately after B's and
P the smallest-x point. Parameter transcription from RFC §3 is
self-validating (a mistyped A or B cannot occur in the stream; a mistyped
G or q fails the group-law checks; p cross-checked against the track
audit's independently reproduced primes — all match).

### Cross-check against BADA55
The BADA55 Research Team's published Sage implementations of the RFC
procedure (bada55.cr.yp.to/brainpool.html, version 2017.01.22) state that
the RFC-procedure implementation "generates all of the standard Brainpool
curves," while the 2005 standard procedure generates only the 512-bit
curve. The A/B overlap was discovered by Bernstein and Lange (2013) and
its shared-SHA-1-input mechanism is analyzed in the BADA55 paper (§5;
published version: SSR 2015, LNCS 9497, pp. 109–139, DOI
10.1007/978-3-319-27152-1_6, eight authors incl. E. Lambooij). Our
independent offsets/predicates/G results agree with that record in every
particular we tested.

### What we did NOT re-execute
Step 9's full security-requirement checks (prime order of each
intermediate candidate curve, class-number and embedding conditions) for
the ~10^3 rejected candidates on each curve's path. The claim that the
documented procedure generates the published parameters therefore rests
on: (i) exact stream occurrence of A and B at consecutive documented
positions for all seven curves; (ii) every cheap A.2 predicate satisfied
at the published pairs, with every intermediate B-skip explained by
step 7; (iii) exact G reproduction at the next seed for all seven
curves; (iv) BADA55's full implementation of the same procedure
generating all seven curves. That is conclusive for the question Result V
posed (do the published coefficients reproduce under the procedure as
documented in RFC 5639 A.2): they do. The manuscript's contrary claim,
its stream-exclusion sentence, and its overlap-novelty claim are
withdrawn in full; the EBP-document bound attached to the old claim is
moot for A/B/G (the RFC procedure is a different, later procedure than
the 2005 standard's — BADA55 §5 — and it is the RFC text this audit
cited).

## Consequences (applied in this round)
- Result V rewritten: Brainpool is a complete reproduction (primes,
  seeds, A, B, G — all seven curves) and becomes the audit's positive
  instance: a record that recomputes in full. Status table: PARTIAL →
  REPRODUCED.
- Abstract (both copies), plain-terms paragraph, §"What Auditable
  Provenance Means" scoring, Contribution Delta (iv), Conclusion, and
  Supplement S2/S3 corrected to match.
- The correction, including this audit's own search-scope error, is
  disclosed in the manuscript (Result V) — the episode is itself
  evidence for the paper's six-artifact recommendation (an evaluation
  log with per-candidate costs would have shown the offsets directly).
- Track records: a correction note is appended to expansion/RESULTS.md;
  brainpool_per_curve_table.json is superseded by the results JSONs in
  this folder.
