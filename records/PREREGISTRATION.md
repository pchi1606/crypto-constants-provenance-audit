# PREREGISTRATION — "First viable or cherry-picked?" forensic audit

**Amended re-freeze, 2026-10-17 (third freeze)** (supersedes the earlier freezes of
the same date). 37 Gate-2 ADJUST items incorporated across two rounds (18 + 19).

No analysis under this preregistration has been run. No skipped-candidate feature
values have been computed or inspected in this track (attestation, §13).

Track: crypto-forensics (NEW). This supersedes nothing — the pilot-1 agent-discovery
track was killed on its own verdict; its materials
(`ANALYSIS-REPORT-FROZEN.md`, `PREREGISTRATION-pilot1-agent-discovery-SUPERSEDED.md`)
are context only.

## 1. Research questions

**Q1 (primary).** In the NIST/X9.62 curve-generation runs identified by Anthropic
(Oct 16, 2026), was each published seed the *first viable candidate* of its run?

Published anomalies: P-256's seed is candidate 1842 while candidate 876 of the same
run was also viable; P-224's run skipped 3 viable candidates; the two ANSI X9.62
runs skipped 7. The selection rule is unknown.

**Q2 (secondary).** Can the B-163 binary-curve seed be placed in an enumerated,
documented hypothesis space of 1990s generation procedures — or systematically
excluded from it?

**What this is not.** This track contains no LLM/agent discovery component. All
inference is explicit, enumerated, deterministic code. The pilot-1 kill (models
cannot do investigative hypothesis prioritization) does not touch this track.

## 2. Verified premises (all established before this preregistration)

- P1. Anthropic's CC0 reproduction code regenerates all 14 published seeds byte-exact
  vs OpenSSL's authoritative `ec_curve.c` (5 NIST prime + 4 NIST binary + 5 X9.62
  example). Pipeline: `srand48(t)` once per run; prime seeds = 20 sequential
  `lrand48()>>23` outputs per candidate; binary seeds = 5 sequential `lrand48()`
  outputs per candidate (with the halved-clock reading for B-233/283/409/571).

  Local reimplementation: `code/reproduce_seeds.py` (SVID lrand48:
  x ← (0x5DEECE66D·x + 0xB) mod 2⁴⁸, srand48(t) sets state (t≪16)|0x330E).

- P2. FIPS 186-2 documents NO seed→base-point derivation (§1.5: "Any point of order
  r can serve as the base point… Each curve is supplied with a base point"; App.
  6.4–6.7 document seed→curve-coefficient-b only). The unexplained base points are
  genuinely open but are OUT OF SCOPE for this track (stated to prevent scope creep).

- P3. Skip inventory as published: 11 skipped viable candidates (P-256: 1; P-224: 3;
  X9.62 runs: 7). Selected: 14 published seeds (10 prime-run selections — §4's
  universe — plus 4 binary-run selections, explained, §7 reference only).

- P4. FIPS 186-2 Appendix 2 specifies a "robust primality test" (error ≤ 2⁻⁸⁰) in
  the DSA context; ECDSA parameter generation defers to ANSI X9.62, which leaves
  the primality test implementation-defined. Period implementations could therefore
  disagree on composite candidates — this justifies the primality-variant panel
  (§4c).

## 3. Gate 0 — checkable preconditions (run first; halt and report on any failure)

- G0a. Re-derive the skip inventory from the verified pipeline UNDER V_LOOSE (§4),
  **including independent order computation with the pinned local stack (PARI/GP
  `ellcard` primary, SageMath SEA cross-check)** — not just seed regeneration. If
  the re-derived counts differ from P3 (11 skipped / 10 prime-run selected — P3's
  "14 selected" includes the 4 binary-run selections, which are §7 reference only
  and not part of §4's universe), HALT: report the discrepancy, do not proceed to
  characterization. Order-disputed exclusion: if a P3-listed skip is marked
  `order-disputed` under the pinned stack, that IS an inventory discrepancy —
  HALT and report; it does not silently reduce the skip count. If re-derived
  ΣN_pub differs from the table below by >1%, HALT (budget sizing).

- G0b. Multi-candidate-run precondition. **Re-seeding detection criterion
  (pre-committed):** for each run, attempt to fit a single session timestamp t
  (second resolution) such that candidates 1…N_pub reproduce as consecutive stream
  positions of `srand48(t)`. Re-seeding is DETECTED iff no single t fits all
  published candidates of a run (inter-candidate stream-continuity fails for every
  t in the window). On detection: HALT and pivot the track to run-identification
  (new preregistration required) — the "candidate n of run" concept is void.

  The G0b search window is the §7 May 1997–Apr 1998 date-window assumption,
  stated explicitly here.

- G0c. Stream-offset uniqueness: verify candidate ordering is invariant under the
  alternative offset conventions (0- vs 1-indexed n; the per/shift/width values in
  `code/reproduce_seeds.py`). If conclusions depend on the convention, report both
  and treat ordering as ambiguous.

## 4. Q1 analysis plan — the first-viable test

**Pinned stack.** ONE primary order-computation implementation: PARI/GP `ellcard`;
cross-check: SageMath SEA (any disagreement → candidate marked `order-disputed`,
excluded from skip counts, reported). Order primality: PARI/GP `isprime()` exactly
(deterministic below 2⁶⁴; Baillie–PSW above) — this is the order-primality test
everywhere unless §4c says otherwise. Seed regeneration: `code/reproduce_seeds.py`.
Python's `random` is not used anywhere. Embedding degree k = multiplicative order
of p modulo q (PARI `znorder`); used only in §4g.

**Viability tiers (pre-committed).**

- V_loose (Anthropic-comparable): prime field p of the required bit size; curve
  order q prime (pinned test); q ≠ p (non-anomalous); cofactor h ≤ 8.

- V_strict: V_loose + h = 1 (pinned) + embedding degree k > 20 (MOV-reduction
  resistance, the threshold used in subsequent standards-consensus practice).

- V_period (sensitivity tier): V_loose with the h ≤ 8 cap removed and replaced by
  the documented period criterion — q prime (pinned test), q ≥ 2^159, embedding
  degree k > 20, q ≠ p. §4a is re-run under V_period; any flipped verdict is
  reported with both tiers and that run's first-viable verdict is marked
  AMBIGUOUS. (Rationale: FIPS 186-2 required a large prime factor q, not a
  cofactor cap; a true-1997 first viable with h > 8 would be misclassified under
  V_loose alone.)

Gate 0a re-derives the skip inventory under V_loose.

**Run→seed mapping (pre-committed under G0).** Values from the verified code;
G0a re-derives.

| Run | Session t (UTC) | N_pub | Skips (P3; per-run split re-derived in G0a) |
|---|---|---|---|
| prime239v1 (X9.62) | 1997-05-15 15:49:03 | 2185 | \ |
| prime239v2 (X9.62) | 1997-05-15 15:49:03 | 2320 | \ |
| prime239v3 (X9.62) | 1997-05-15 15:49:03 | 3048 | / 7 across the five X9.62 runs |
| prime192v2 (X9.62) | 1997-05-18 14:45:34 | 6013 | / |
| prime192v3 (X9.62) | 1997-05-18 14:45:34 | 5228 | / |
| P-192 | 1997-05-18 14:45:34 | 139 | 0 |
| P-521 | 1997-08-08 01:12:04 | 1136 | 0 |
| P-256 | 1997-08-16 01:52:34 | 1842 | 1 |
| P-384 | 1997-08-30 14:50:08 | 2688 | 0 |
| P-224 | 1998-04-03 12:52:07 | 7026 | 3 |

ΣN_pub = 31,625 (10 prime runs). Runs sharing a stream are enumerated
independently per run (n ≤ N_pub(run)); cross-run candidate identity is reported
descriptively. Seed representation for all lexicographic comparisons: MSB-first
hex string.

**4a. Exact first-viable check (deterministic, per run).** Enumerate candidates
n = 1 … N_pub(run). Is published n == min{viable n} under V_loose? Record all
skipped viable n < N_pub.

**4b. Ordering rules (innocent explanations).** All rules operate on the BOUNDED
prefix n ∈ [1, N_pub] — last-viable is undefined on an infinite stream; nothing
after N_pub is examined or assumed. Pre-committed rule list; no others examined:

- R1 forward first-viable (≡ §4a).

- R2 reverse: last viable candidate within the bounded prefix.

- R3 race / first-finisher-wins (genuine wall-clock race): k workstations,
  k ∈ {2,4,8}; workstation j evaluates candidates with (n−1) mod k = j in
  increasing n (0-indexed phases φ over 1-indexed n — committed convention; the
  committed implementation is authoritative). Per-candidate evaluation cost is
  measured empirically with the pinned stack during §4a enumeration
  (order-computation + primality-test wall time per candidate, recorded before
  §4b runs; identical-machine assumption stated — no cross-machine skew
  modeled). Each workstation accumulates its own candidates' measured costs in
  evaluation order; the published seed is the viable candidate with the earliest
  cumulative completion time; ties broken by lowest j. (This is a genuine race,
  not degenerate: differing per-candidate costs can crown a non-first-viable
  winner. Marginal cost is bookkeeping — orders are already computed in §4a.)

- R4 strided sub-stream first-viable: every 2nd / every 3rd candidate of the
  candidate stream, 0-indexed phases φ ∈ {0,1} / {0,1,2} over (n−1) mod 2 /
  mod 3 (same convention as R3); first viable within the sub-stream.

**Match criterion (pre-committed):** a rule explains the data only if it
reproduces the published selection in all 10 prime runs in the table (skip and
no-skip runs alike; §4's universe is the prime runs — the 4 binary runs are
explained and §7 reference only).

**Partial matches** (strict subset of runs) are reported as partial with the run
list — never promoted. **Coincidence rule:** if several rules reproduce the full
selection set, report ALL of them; the data cannot distinguish them and no single
rule is claimed.

**4c. Primality-test variant panel (mundane-explanation guard).** Rationale
(corrected): Miller–Rabin is one-sided — a correct implementation never declares
a prime composite, so "false-negative MR rejection" of a viable candidate cannot
happen. The panel's actual function is the reverse: guarding against
FALSE-POSITIVE viability grants — a weak test declaring a composite-order curve
"prime" would manufacture phantom skips. Re-run the order-primality test under
5 pinned variants: MR bases {2} with 1 pass;
{2,3} with 5 passes; {2,3,5,7,11} with 10 passes; trial division to 10³ then MR
{2,3,5,7,11} × 10 passes; trial division to 10⁶ then MR {2,3,5,7,11} × 10
passes. Each variant is one deterministic pass over the listed bases after trial
division to the stated bound (fixed-base deterministic MR has no probabilistic
"rounds" — "×N passes" means N sequential passes over the base list; the
algorithm is fully deterministic). A skip counts as *genuinely skipped-viable*
ONLY if the order tests prime under ALL variants. Every order is additionally cross-checked
PARI-`ellcard` vs Sage-SEA (§4 pinned stack).

The genuine 1997 false-negative route is implementer-side evaluation failure
(buggy Schoof/SEA code, timeout on 1997 hardware): any candidate whose order
computation exceeds 20× the median per-candidate order-computation wall time in
that run AND 10 s absolute wall-clock is flagged
`possibly-unevaluated-in-1997` — a mundane category, NOT counted as
skipped-viable, reported separately.

**4d. Batch-then-pick rules (innocent explanation).** Pre-committed list; no
others: lexicographically smallest / largest seed (MSB-first representation,
§4); min / max seed Hamming weight; median-viable (median of viable n in the
bounded prefix; even-count ties broken downward). (Last-viable lives in R2.)

**4e. Multi-invocation conflation (innocent explanation) — explicit grid.**

- Crash/restart: r ∈ {1,2,3} restarts × Δt ∈ {0 s, 1 s, 60 s, 3600 s} (12
  combos); segment k seeded srand48(t + k·Δt), k = 0…r (stated explicitly);
  candidate index n runs over the CONCATENATED stream (segment k's candidates
  in order, then segment k+1; n ≤ N_pub); first-viable over the concatenated
  enumeration.

- Staging orders (SEPARATE from the restart grid — 15 configs total, not 36;
  rationale: staging orders are evaluation-order variants of the
  single-timestamp stream, independent of restart; crossing would triple cost
  for no additional innocent-explanation coverage): {full (p-primality + order
  per candidate, one pass); p-first (p-primality over all candidates, then
  order only on p-prime ones); order-only}. Under p-first, candidates failing
  p-primality are marked `unevaluated` (not `skipped-viable`).

- Transcription: byte-diff of every published seed against OpenSSL's
  `openssl_seeds.txt`.

- **Cost estimate (pre-committed).** Each restart combo re-enumerates up to
  ΣN_pub = 31,625 candidates with dual-stack order computation ≈ 12× the §4a
  order-computation cost. If §4a's measured per-candidate cost projects the
  restart grid above the §9 cap, §4e is SCOPED: the restart grid runs only on
  runs where §4a–4d/4g leave skips unexplained, and the Sage cross-check is
  dropped for §4e (PARI-only; rationale: §4e is an ordering-sensitivity check
  and order values are already cross-validated in §4a). The scoping choice is
  made from the measured §4a cost BEFORE §4e runs, and recorded.

- **Config priority order (pre-committed; deterministic degradation).** Restart
  combos execute in [(r=1,Δt=0s), (1,1s), (1,60s), (1,3600s), (2,0s), (2,1s),
  (2,60s), (2,3600s), (3,0s), (3,1s), (3,60s), (3,3600s)], then the 3 staging
  orders. If the cap binds, later configs are `unevaluated` and reported as
  such — degradation is deterministic, not order-dependent.

No other §4e scenarios.

**4f. Human-in-the-loop.** If no rule in 4b–4e and 4g reproduces the selections,
the outcome is pre-committed as **"selection rule unidentified"** — reported
exactly thus, never spun toward cherry-picking. This path is validated by C2
run (d) (§8): the machinery must reach §4f and emit the verbatim string, naming
no listed rule.

**4g. Strict-viability filter (innocent explanation).** Re-evaluate all candidates
under V_strict (h = 1 pinned, k > 20). If every skipped-viable (V_loose)
candidate fails V_strict while all published selections pass V_strict ⇒ the
skips are explained by documented strength criteria — a mundane explanation.
Report the per-candidate (V_loose, V_strict) matrix for every run.

**Look-elsewhere guard (pre-committed).** The §4b–4e/§4g battery tests 37
selection-relevant rules: 10 ordering (R1, R2, 3× R3 k-values, 5× R4
phase/stride combos) + 5 primality-panel (§4c) + 5 batch-pick (§4d) +
16 multi-invocation (12 restart + 3 staging + 1 transcription) + 1
strict-viability (§4g). If any mundane rule reproduces the full 10-run
selection set, the permutation null is simulated: randomize the selected label
among each run's viable candidates (one selected per run, observed viable
counts preserved), re-run the full §4 battery, ≥10,000 reps with pinned PRNG
seed 19970816 (committed). Estimated: P(≥1 of 37 rules matches all 10 runs by
chance). Any reported match is framed as "consistent with [rule]" with the
simulation p-value printed alongside — never as identification.

## 5. Q1 characterization plan — exploratory only

Reached only for runs where §4 ends at §4f (no mundane rule explains the
selection) AND the run is a NIST prime-field run (P-192/224/256/384/521).

**Partial-explanation rule (pre-committed):** §5 runs on the unexplained subset;
if §4 explains every run, §5 is VACUOUS ("no unexplained runs; §5 vacuous").
X9.62 runs with unexplained skips are reported DESCRIPTIVELY only
(per-candidate feature values, run narratives) — no test, no holdout, no
inference.

**Population.** Selected vs skipped-VIABLE candidates, STRATIFIED BY RUN, where
viable = V_loose + all-§4c-variants + minus `possibly-unevaluated-in-1997` flags.
Skipped NON-viable candidates are never in the comparison set.

**Preregistered features (3, fixed BEFORE any skipped-candidate values are
examined):**

- F1. Seed Hamming weight (160-bit; expected 80) — "looks random" aesthetics.

- F2. Leading zero bits in seed — cosmetic; humans notice leading zeros.

- F6. bit-length(q) − bit-length(p) — retained as a pre-committed sanity feature;
  near-zero variance acknowledged; a "significant" F6 would indicate a bug, not
  a discovery.

(Cut with reasons: F8 degenerate — all selected at F8 = n/N_pub = 1.0 by
construction, a tautology; F7 identically 1 for prime-order curves; F5 infeasible
at 521 bits; F3/F4 are viability-tier questions answered by the §4g
strict-viability filter, not §5 features.)

**Statistics (pre-committed).** Stratified exact permutation test by run (labels
permuted within runs only); test statistic = sum of within-run Wilcoxon
rank-sums; two-sided; Holm correction across the 3 features. Report ALL 3
regardless of outcome, with medians and rank-biserial effect sizes.

**Power reality (pre-committed).** The stratified permutation test's minimum
achievable two-sided p = 2 / ∏_runs C(n_run, 1) over unexplained NIST runs (one
selected per run; n_run = selected + skipped-viable candidates in that run).
Under P3 counts (P-256: C(2,1)=2 labelings; P-224: C(4,1)=4 labelings;
8 assignments): minimum two-sided p = 1/4. Recomputed exactly from G0a-re-derived
counts before §5 runs. Pre-commit: if min achievable p > α/3 (α=0.05,
3 features), §5 is DESCRIPTIVE-ONLY — effect sizes + the verbatim honest
negative, no significance claim regardless of the observed p. Perfect separation
can never clear Holm at α=0.05 at these n; a null is the expected outcome.

**Zero-variance guard (pre-committed):** if any feature has exactly zero
within-run variance across the comparison set, it is dropped from the Holm
family (p reported as 1.0, noted degenerate) — it cannot distinguish anything
and would distort the correction.

**Pre-committed honest negative (printed verbatim in the manuscript if null).**

*"First-viable refuted; no preregistered property distinguishes selected from
skipped viable candidates; selection rule unidentified."*

## 6. Outcome→interpretation table (binding)

| Outcome | Interpretation | Hedge (printed with the claim) |
|---|---|---|
| Q1: published == first viable in every run | Consistent with straightforward generation | Does NOT close the story: run selection itself is unobserved (runs could have been cherry-picked). First-viable ≠ proof of absence. |
| Q1: fails, mundane rule(s) reproduce the FULL 10-run selection set | Explained = "consistent with"; report ALL reproducing rules with the §4 look-elsewhere simulation p-value | A match is never uniquely identified (coincidence rule, §4b); "explained" never means "uniquely identified". |
| Q1: a rule reproduces only a strict subset of runs | Partial match — reported with the run list, never promoted to "explained" | — |
| Q1: fails, characterization finds a distinguishing property | Report property + statistics; exploratory | Selection ≠ backdoor. A property is not a motive and not evidence of deliberate selection. |
| Q1: fails, nothing distinguishes (§5 negative) | "Selection rule unidentified" | Inconclusive results are never writable as insinuation. |
| Any run: a candidate with n < N_pub times out (60 s, our stack) or is unevaluated within the CPU cap | That run's first-viable verdict is INDETERMINATE — reported "inconclusive (timeout/unevaluated)", never "holds" | — |
| Q2: B-163 falls in enumerated space | Explained; report mechanism + replayable artifact | Process attribution ≠ proof of benignity (DUAL_EC lesson). |
| Q2: B-163 excluded within box | Publishable exclusion within stated bounds | Exclusion is bounded by the enumerated space AND conditional on the date-window assumption (§7). |
| Any inconclusive arm | Reported as inconclusive | Never spun. |

No across-run inference of any kind is licensed: the null is undefined and run
selection is unobserved. A disclaimer cannot repair this. "Story closed"
framing is BANNED for any within-run pass.

## 7. B-163 arm

**Date-window assumption (explicit).** All timestamp searches assume the true
generation timestamp falls in May 1997–Apr 1998. Every exclusion claim is
conditional on this assumption, printed with it. **Session timestamps (pinned,
from the verified code):** 1997-05-15 15:49:03, 1997-05-18 14:45:34,
1997-08-08 01:12:04, 1997-08-16 01:52:34, 1997-08-30 14:50:08,
1998-04-03 12:52:07 (prime runs), and 1998-04-17 15:24:18 (binary session;
earliest binary run). These 7 are "the known session timestamps" wherever
referenced below (H8, H9). **Priority region (defined):** ±60 days around each
of the 7 session timestamps — the same region as search-order step (1).

**Extraction formula (authoritative, from `code/reproduce_seeds.py`).** State
x ← (t≪16)|0x330E; for i in 0…per·n−1: x = (0x5DEECE66D·x + 0xB) mod 2⁴⁸;
candidate n's seed = concatenation over the last `per` steps of hex(x>>shift)
zero-padded to `width` hex digits. Committed tuples: prime (20,40,2), binary
(5,17,8). Reconciliation with P1's prose: glibc lrand48() returns the high 31
bits of the 48-bit state (state>>17); (state>>17)>>23 = state>>40, so
"lrand48()>>23" ≡ x>>40, and 20 outputs × 8 bits = 160-bit seed. Binary
"lrand48()" with no shift: x>>17 formatted as 8 hex digits (32 bits) × 5
outputs = 160 bits.

**Zero-cost first step.** Check whether B-163's published seed occurs at any other
offset of the already-identified streams (different per/shift/width of the known
runs). Run before the grid.

**Enumerated hypothesis space** (grid committed below; implementation in C,
single committed file; throughput benchmarked during C3 calibration and printed;
search order: (1) ±60 days around each known session timestamp, all H-configs;
(2) remainder of the window, chronological; the searched region — timestamp
ranges × configs — is logged and printed verbatim with any exclusion claim):

- H1. lrand48/srand48 indexing grid over `code/reproduce_seeds.py` parameters
  (authoritative definition): per ∈ {1,…,20}, shift ∈ {0,…,47}, width ∈ {2,4,8}
  hex digits. Includes the verified (20,40,2) and (5,17,8) configurations.

- H2. Clock-divisor mappings of tv_sec: {t//d : d ∈ {2,4,8,1000,10⁶}} ∪ {t×2}.

- H3–H7. PRNGs {glibc `rand()`, BSD `random()`, ANSI C LCG, Java 48-bit LCG,
  `drand48()`-family extraction variants} × seeds {t, t//2, t>>1}, t = tv_sec
  over the window. H6 extraction spec (committed): state s ← (0x5DEECE66D·s +
  0xB) mod 2⁴⁸; per call output (s>>16) & 0xFFFFFFFF (32 bits); 5 outputs packed
  MSB-first per candidate (160-bit seed).

- H8. pid-mixed seeding: {srand48(t^pid), srand48(t+pid), srand48(pid),
  srand(t^pid)} × pid ∈ {100,…,9999} × t within ±600 s of the 7 known session
  timestamps (stated limitation: pid range and session-adjacency are bounds, a
  null does not cover outside them). clock()-based seeding {clock(),
  clock()/10⁶} under the same t-grid (weakest timestamp-family member; assumption
  stated).

- H9. gettimeofday mappings: {tv_sec, tv_sec//2, tv_sec×10⁶+tv_usec,
  tv_usec alone, (tv_sec×10⁶+tv_usec)>>1}; usec-bearing mappings evaluated at the
  7 known session timestamps ±1 s over usec ∈ {0,…,999999} (stated limitation).

- H10. Non-PRNG seeds — explicit committed list (each hashed with SHA-1 → 160
  bits MSB-first, and MD5 → 128 bits + first 32 bits of SHA-1 of the same input):
  "The Magic Words are Squeamish Ossifrage"; "Now I, even I, would celebrate in
  spring the birth of roses"; "How do I love thee? Let me count the ways";
  "To be, or not to be: that is the question"; "Call me Ishmael";
  "It was the best of times, it was the worst of times";
  "The quick brown fox jumps over the lazy dog"; "etaoin shrdlu";
  "All work and no play makes Jack a dull boy"; "NIST FIPS 186"; "ANSI X9.62";
  "nothing up my sleeve"; "B-163"; "SSLeay"; "Eric Young"; "1998"; plus the
  binary expansions of π, e, √2 (first 160 bits). Plus hashed timestamps:
  SHA-1/MD5 of ASCII-decimal t and lowercase-hex t over the priority region.

- **Explicitly scoped OUT:** /dev/urandom and hardware RNG (unfalsifiable — any
  output is possible, so no exclusion is meaningful). lcong48 with non-default
  (a,c): no attested 1990s-Unix use found in the contemporary-code survey —
  excluded with this stated limitation. Era MD5-counter PRNGs: no documented
  1990s-Unix construction found; the counter space is unbounded — excluded with
  this stated limitation.

- H11. Default/unseeded PRNG states: (a) srand48() never called — state
  (0≪16)|0x330E (the SVID default, equivalent to srand48(0); committed
  assumption); (b) rand() without srand — seed 1. Both streams use the same
  (per,shift,width) extraction grid as H1. Rationale: a program that forgot to
  seed is period-plausible and fully enumerable; omitting it would be
  unjustified.

**Reference-vector validation (pre-committed).** Before B-163 scoring, EVERY
H-space PRNG implementation must reproduce its published reference vectors,
recorded with provenance in `code/prng_reference_vectors.py`: glibc `rand()`
(glibc manual test vectors); BSD `random()` (4.4BSD `random(3)`); Java LCG
(documented `java.util.Random` sequence); lrand48/drand48 (SVID/POSIX reference
values); ANSI C LCG (committed constants a=1103515245, c=12345, m=2³¹;
vectors recorded with provenance). Any implementation failing its vectors is
excluded; a B-163 null resting on an unvalidated implementation is
uninterpretable — pre-committed.

**Completeness framing (non-circular).** The claim is NOT "the enumeration is
complete because we enumerated it." The claim is: exclusion is bounded by the
enumerated space above AND conditional on the date-window assumption. Both
bounds are printed with every exclusion.

**Positive-control calibration (C3).** Before scoring B-163, run the B-163
pipeline on the four EXPLAINED binary seeds (B-233/283/409/571): the method must
recover the halved-clock reading — otherwise a B-163 null is uninterpretable.

**Time-box.** Pre-committed budget of 80 CPU-hours for the B-163 grid. On
exhaustion: report exclusion-within-searched-region with the exact region, not
open-ended "still looking."

## 8. Positive controls

- C1. **Pipeline control** (already passed, 14/14 byte-exact reproduction) —
  seed regeneration is real. (Validates seed regeneration ONLY, not the novel
  viability machinery — that is C1b's job.)

- C1b. **Order-recomputation control.** Recompute the orders of the 14 published
  curves with the pinned stack: must match the FIPS 186-2 / X9.62 documented
  prime q values exactly. Plus ≥1 composite-order control curve (constructed over
  P-192's field with random b at control-build time, verified composite-order by
  both stack implementations): must be REJECTED by the order-primality test.
  C1b passes iff 14/14 match AND the composite control is rejected.

- C2. **Synthetic selection-rule recovery.** 4 synthetic runs, stream length 2000
  candidates each, streams = lrand48 with FIXED DOCUMENTED synthetic timestamps
  t_syn ∈ {1600000000, 1600000001, 1600000002, 1600000003} (committed; Unix
  seconds). Viability via the REAL pipeline (pinned stack, 60 s per-candidate
  timeout). **Acceptance criteria (pre-committed):** every run must contain ≥2
  viable candidates in its 2000-prefix (so R1 cannot accidentally hold for runs
  (b)–(d)); run (c): the min-Hamming-weight viable candidate must not be the
  first viable (else §4d is not the discriminating rule); run (d): ≥3 viable
  candidates (so second-viable is distinct from first- and last-viable). Any
  run failing acceptance is regenerated with the next documented synthetic
  timestamp (t_syn+1, t_syn+2, …) until acceptance; final timestamps are
  recorded. Planted rules:

  (a) first-viable → machinery must name "forward first-viable" (§4a); §5 not
  reached.

  (b) last-viable (bounded prefix) → machinery must name "reverse
  (bounded-prefix last-viable)" (§4b R2); §5 not reached.

  (c) min seed Hamming weight → §4d must name it. The §5 machinery is
  additionally run on run (c) as a STANDALONE power check (not gated on §4
  reaching §4f): the F1 statistic must attain its minimum achievable
  two-sided p — computed from the synthetic run's label counts — with the
  effect in the planted direction. C2(c) is standalone power validation
  (it shows the §5 machinery can detect a planted effect at this n); it
  does not gate real-data §5 (real-data §5 gating is §5's own
  descriptive-only rule).

  (d) second-viable — UNLISTED (not in §4b–4e, §4g) → after generation,
  programmatically VERIFY that no listed §4b–4e/§4g rule reproduces run
  (d)'s selection; if any does, regenerate with a new documented synthetic
  timestamp and re-verify (this prevents correct machinery from failing
  C2(d) by coincidence — e.g. planted second-viable coinciding with R2 on
  a 2-viable prefix or with a strided rule). Then the machinery must reach
  §4f and emit the verbatim "selection rule unidentified" string, naming NO
  listed rule (spurious naming = FAIL). §5 outcome on (d) is not pass/fail.
  C2 passes iff all four pass. On failure: HALT — the machinery is
  uninterpretable on real data. C2 must pass before real-data §5 is interpreted.

- C3. **Explained-binary calibration + throughput benchmark** for the B-163 arm
  (§7): the method must recover the halved-clock reading on the four explained
  binary seeds (B-233/283/409/571); the measured per-(t,config) throughput is
  recorded as the benchmark against which §7's 80-CPU-hour budget is sized.

## 9. Stop rules and budget

- Deterministic grid: stop when the preregistered grid (§4, §7) is complete.

- Hard caps: 100 CPU-hours total for Q1 (ΣN_pub = 31,625 candidates;
  per-candidate timeout 60 s). **Timeout worst case acknowledged:** 31,625 ×
  60 s = 527 CPU-hours exceeds the cap — the CAP BINDS FIRST; candidates not
  reached are `unevaluated`; any run with an unevaluated candidate at n < N_pub
  is indeterminate per §6 (never "holds").

- 80 CPU-hours for the B-163 grid (§7).

- **$0 budget.** Public data and code only. CPU-only VM. No human subjects.

- **Control compute accounting (pre-committed):** C1b, C2, C3, and G0a
  order-recomputation count OUTSIDE the §9 caps (validation, run once each).
  The 100-CPU-hour Q1 cap covers §4 real-data enumeration only; the
  80-CPU-hour B-163 cap covers the §7 grid only. Actual control compute is
  recorded in the log.

## 10. Failure taxonomy

- **environment:** Sage/PARI unavailable, CPU budget exceeded, code defect in the
  FIPS reimplementation → feasibility failure → fix or KILL the track, NEVER a
  scientific negative.

- **reasoning:** nulls per the outcome table (§6) → scientific result, reported
  with hedges.

- **resource:** time-box exhausted → report exclusion-within-box / partial grid.

- **timeout-indeterminate:** per-candidate 60 s timeout (or cap-exhaustion)
  before N_pub → that run's first-viable verdict is indeterminate; reported
  "inconclusive (timeout/unevaluated)" per §6, never "holds".

- **ambiguous:** Gate 0 fails (inventory mismatch, re-seeding detected, ordering
  ambiguous) → HALT, report, new preregistration required before any pivot.

## 11. Decontamination — not applicable, stated explicitly

No LLM, agent, or trained model participates in any analysis step. All inference
is explicit enumerated code over public documents. The pilot-1 parroting
confound cannot apply: there is no model to be contaminated, no trace to leak,
no training cutoff to pin. The contamination-analogous risk in this track is
*analyst* knowledge of published answers biasing feature selection — controlled
by §5 (features fixed before any skipped-candidate values are examined) and
the §13 attestation.

## 12. Venue framing (settles after the claim, per pipeline rules)

Claim: "a complete forensic audit of the most-scrutinized standards generation
in history, with a reusable template for verifiable-randomness audits" — the
template (reproduce → enumerate → exclude, with preregistered hedges) transfers
directly to PQC-era standards, where verifiable randomness is again load-bearing.

Honest ceiling: USENIX Security / IEEE S&P workshop, or IEEE S&P magazine.
Floor: IACR ePrint. TMLR is the wrong venue (not an ML paper). Venue decided
from the evidence, not before.

**Manuscript structure (pre-committed).** Deterministic spine: G0 re-derivation →
§4 mundane-rule results, each with its §6 outcome-table hedge. §5 as a LABELED
exploratory section; the §5 honest negative printed verbatim if null. B-163 arm
as its own section with the searched region printed. §14 hedges in the
discussion. No restructuring after results.

## 13. Attestations

- No skipped-candidate feature value (F1/F2/F6) has been computed or inspected in
  this track as of this freeze. Features were chosen from 1997-era cryptographic
  practice, not from the data. **Selected-candidate disclosure:** the 14
  published seeds are public constants necessarily handled during pipeline
  verification (P1/C1); any incidental computation of their F1/F2 values in that
  context is disclosed here. The §5 comparison's evidentiary weight rests on the
  SKIPPED candidates' values, which have not been computed or inspected.

- The §4b–4e innocent-explanation lists and the H10 passphrase list were
  constructed with knowledge of the published skips (they had to be — they
  respond to them) but are FIXED before any testing against real selections,
  and each entry is justified from 1990s implementation practice, not from the
  skip data. No list is modified after seeing results.

- The skip inventory (11 skipped / 14 selected) is taken from Anthropic's
  published analysis; Gate 0 re-derives it independently before use.

- Pilot-1's sealed synthetic ground truth (`data/synthetic_ground_truth.sealed`)
  belongs to the killed agent-discovery track and will not be opened or reused
  here; C2 generates fresh synthetic runs.

## 14. What will NOT be claimed (binding hedges)

- Selection ≠ backdoor. First-viable ≠ proof of absence. Inconclusive ≠ insinuation.

- A distinguishing property is not a motive and not evidence of deliberate
  selection. §5 is exploratory-only.

- Process attribution is not proof of benignity (DUAL_EC_DRBG: the backdoor was
  in the *design*, not the generation process).

- B-163 exclusion is bounded by the enumerated space AND conditional on the
  May 1997–Apr 1998 date-window assumption.

- No "story closed" framing for any within-run result. No generalization beyond
  the audited runs. Run selection is unobserved.

- Defensive cryptanalysis of public constants only; ECDSA itself is unaffected;
  no new attack is presented.

---

*Amended re-freeze 2026-10-17, third freeze (37 Gate-2 ADJUST items incorporated
across two rounds). No analysis under this preregistration has been run. Next:
delta check on the amended sections, then pilot execution on PURSUE.*
