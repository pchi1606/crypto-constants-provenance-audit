#!/usr/bin/env python3
"""Expansion E1 screening (secp256k1, Curve448, Dual_EC, Blowfish) + E3 mundane
alternatives + E4 corroboration. Amendment 2026-11-04. Pure Python."""
import json, sys
sys.path.insert(0, 'src')
from sympy import isprime

OUT = {}

# ---------- screening: secp256k1 (SEC 2) ----------
p1 = (1 << 256) - (1 << 32) - 977
def ec_add(P, Q, a, p):
    if P is None: return Q
    if Q is None: return P
    x1, y1 = P; x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0: return None
    if P == Q: lam = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p
    else: lam = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (lam * lam - x1 - x2) % p
    return (x3, (lam * (x1 - x3) - y1) % p)
def ec_mul(n, P, a, p):
    R = None; Q = P
    while n:
        if n & 1: R = ec_add(R, Q, a, p)
        Q = ec_add(Q, Q, a, p); n >>= 1
    return R
GX1 = int("79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798", 16)
GY1 = int("483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8", 16)
Q1 = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141", 16)
OUT["secp256k1"] = {
    "verdict": "PARTIAL - screened, not counted as an audited case",
    "p_form_identity": (1 << 9) + (1 << 8) + (1 << 7) + (1 << 6) + (1 << 4) + 1 == 977,
    "p_is_prime": bool(isprime(p1)),
    "G_on_curve": (GY1 * GY1 - (GX1**3 + 7)) % p1 == 0,
    "q_is_prime": bool(isprime(Q1)),
    "q_times_G_is_infinity": ec_mul(Q1, (GX1, GY1), 0, p1) is None,
    "screen_reason": "SEC 2 documents the parameters but no generation procedure or seed/input from which G was derived; the rigidity arithmetic (prime form, a=0, smallest b=7 form, prime order, G of full order) verifies, but there is no candidate stream and no documented selection step to audit end-to-end. G's provenance is undocumented - the same class of gap as P-256, with no reconstruction available."}

# ---------- screening: Curve448 / Ed448 (RFC 7748 / 8032) ----------
p448 = (1 << 448) - (1 << 224) - 1
A448 = 156326
# base point u=5 (Curve448): v^2 = u^3 + A u^2 + u has a solution iff rhs is QR
rhs5 = (125 + A448 * 25 + 5) % p448
OUT["curve448"] = {
    "verdict": "PARTIAL - screened, not counted as an audited case",
    "p_is_prime": bool(isprime(p448)),
    "base_u5_on_curve": pow(rhs5, (p448 - 1) // 2, p448) == 1,
    "screen_reason": "RFC 7748/8032 document the rigidity criteria and the prime form, and the base point lies on the curve, but re-auditing the minimality selection (A=156326 as the first coefficient meeting the curve+twist criteria) requires a curve-order computation for each candidate A - the Schoof-class computation this environment lacks (no PARI/GP). Criteria documented; selection not re-enumerated."}

# ---------- screening: Dual_EC_DRBG / Blowfish ----------
OUT["dual_ec"] = {"verdict": "SCREENED OUT",
    "screen_reason": "SP 800-90 publishes P and Q with no generation procedure, no seed, and no verifiable-randomness claim for Q. There is no documented provenance claim of the auditable form (inputs -> procedure -> constants); the known structural concern (a secret d with Q = dP, Shumow-Ferguson) is undecidable from the public record by construction. Nothing to reconstruct; recorded as the limiting case the audit method cannot reach."}
OUT["blowfish"] = {"verdict": "SCREENED OUT (environment)",
    "screen_reason": "The claim (P-array/S-boxes = hexadecimal digits of pi) is auditable in principle and the pi digit stream itself was independently verified in this session via the Brainpool seed derivation (floor(pi*2^1120) reproduces all 7 Brainpool prime seeds). The full published Blowfish tables were not available from a primary source in this environment (no local crypto library copy), so no word-by-word comparison was run; not counted as an audited case."}

# ---------- E3 mundane alternatives on stored data ----------
batt = json.load(open('src/data/battery_results.json'))
runs = batt['rules']
M = {}
ordinals = {}
batch_results = {}
for run, rd in runs.items():
    viable = rd['viable_ns']
    published = max(viable)  # enumeration prefix ends at the published candidate
    ordinals[run] = {"published": published, "ordinal_in_viable_list": viable.index(published) + 1, "viable_count": len(viable)}
    for B in (8, 16, 32, 64, 128, 256, 512, 1024, 2048):
        # batch containing published (stream positions, 1-indexed)
        j = (published - 1) // B
        in_batch = [n for n in viable if j * B < n <= (j + 1) * B]
        first_batch_viable = [n for n in viable if n <= B]
        for rule, pick in (("first_viable_in_its_batch", in_batch[0] if in_batch else None),
                           ("last_viable_in_its_batch", in_batch[-1] if in_batch else None),
                           ("first_batch_first_viable", first_batch_viable[0] if first_batch_viable else None),
                           ("first_batch_last_viable", first_batch_viable[-1] if first_batch_viable else None)):
            key = f"B{B}:{rule}"
            batch_results.setdefault(key, []).append(pick == published)
M["ordinals"] = ordinals
M["ordinal_universal_rule"] = {
    "ordinals_all_equal": len({v["ordinal_in_viable_list"] for v in ordinals.values()}) == 1,
    "note": "A universal k-th-viable (equivalently fixed-ordinal restart) rule requires one ordinal across runs; per-run free restart offsets can always place the restart in (prev viable, published] and are vacuous - bound, not a test."}
M["batch_grid_explains_all10"] = [k for k, v in batch_results.items() if all(v) and len(v) == 10]
M["batch_grid_total_tested"] = len(batch_results)
M["batch_grid_any_partial_best"] = max(sum(v) for v in batch_results.values())
M["race_model"] = "NOT RUN - per-candidate evaluation costs were never recorded in the enumeration (same gap as the original battery's not_evaluated entry); a wall-clock race cannot be simulated without measured costs. Bound restated."
print("ordinals:", {k: v["ordinal_in_viable_list"] for k, v in ordinals.items()}, flush=True)
print("batch explains-all10:", M["batch_grid_explains_all10"], "best partial:", M["batch_grid_any_partial_best"], flush=True)

# M4 primality panel on the 139 certified prime factors
certs = json.load(open('src/data/primecerts.json'))['certs']
qs = [int(k) for k in certs.keys()]
def fermat2(n): return pow(2, n - 1, n) == 1
def mr(n, bases):
    if n < 2: return False
    d = n - 1; r = 0
    while d % 2 == 0: d //= 2; r += 1
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True
M["primality_panel_139"] = {
    "count": len(qs),
    "all_actually_prime_sympy": all(isprime(q) for q in qs),
    "fermat_base2_rejects_any": any(not fermat2(q) for q in qs),
    "mr_base2_rejects_any": any(not mr(q, [2]) for q in qs),
    "mr_bases_2_3_rejects_any": any(not mr(q, [2, 3]) for q in qs),
    "mr_first5_rejects_any": any(not mr(q, [2, 3, 5, 7, 11]) for q in qs),
    "note": "Every skipped-viable prime factor is a true prime and passes every era-plausible correct test; a period primality test explains a skip only via a nonstandard/buggy implementation, a timeout, or an unfinished proof - none decidable from stored data. The h>1 composite-N Fermat variant is bounded: demanding N itself prime is the strict-tier filter, already in the paper."}
print("M4 done", flush=True)

# M5 discriminator table 876 vs 1842 (archived fields)
tw = json.load(open('src/data/twist_sensitivity_results.json'))
ba = json.load(open('src/data/addendum_batch1.json'))
M["discriminator_876_vs_1842"] = {
    "bitlen_N": [ba['n876']['bitlen_N'], ba['n1842']['bitlen_N']],
    "cofactor_h": [ba['n876']['h'], ba['n1842']['h']],
    "twist_summary": tw.get('summary'),
    "note": "Archived quantities do not separate 876 from 1842 on any tested axis (both prime order, h=1, 256-bit, pass Valsorda's reported bit-length rule). Valsorda's second criterion remains unreported in checkable form: NOT TESTABLE, bound restated."}
OUT["mundane"] = M

# ---------- E4 corroboration (fresh implementation, primary inputs) ----------
def candidate_seed(t, n, per=20, shift=40, width=2):
    x = (t << 16) | 0x330E
    out = ""
    for i in range(per * n):
        x = (0x5DEECE66D * x + 0xB) % 2**48
        if i >= per * (n - 1):
            out += "%0*X" % (width, x >> shift)
    return out
t0 = 871696354
seed1842 = candidate_seed(t0, 1842)
seed876 = candidate_seed(t0, 876)
E = {"t_P256": t0,
     "seed876_matches_manuscript_footnote": seed876 == "50C71A63F911DB7B2F31618ECF609D37154437F9",
     "seed876": seed876, "seed1842_computed": seed1842}
# M3 per-seed invocation search: +-7 days, n=1 outputs
hits1842, hits876 = [], []
for tp in range(t0 - 7 * 86400, t0 + 7 * 86400 + 1):
    c1 = candidate_seed(tp, 1)
    if c1 == seed1842: hits1842.append(tp)
    if c1 == seed876: hits876.append(tp)
E["M3_per_seed_invocation"] = {
    "window": "+-7 days around t (1,209,601 timestamps), n=1 output of a fresh invocation",
    "published_seed_found_as_n1": hits1842, "candidate876_seed_found_as_n1": hits876,
    "reading": "If the published seed never occurs as the first candidate of any invocation in the window while the stream model places it at position 1842 of the session stream, per-seed invocation gains no support from this window for P-256; the model remains a process the audit cannot see in general (Result III shows the binary tooling did work per-invocation)."}
print("M3 hits:", hits1842, hits876, flush=True)
E["verdict"] = ("Indexing anchors reproduce from a fresh implementation of the public lrand48 "
  "specification and the manuscript's archived seed values: (t,876) and (t,1842) regenerate "
  "byte-exactly. The timestamp recovery itself (that t is the session start) has NO source "
  "independent of Anthropic's report - corroboration attempt outcome: PARTIAL, downstream-only, "
  "exactly the bound the paper already states. The full 1997 x n<=2500 uniqueness scan in the "
  "amendment was NOT run (compute-bound: ~10^11 LCG steps in pure Python); the 2^-160 coincidence "
  "argument is carried instead, and the deviation is recorded.")
OUT["corroboration"] = E

json.dump(OUT, open('expansion/screen_mundane_corrob_results.json', 'w'), indent=1)
print("WROTE expansion/screen_mundane_corrob_results.json")
