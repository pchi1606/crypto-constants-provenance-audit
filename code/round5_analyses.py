#!/usr/bin/env python3
"""Round-5 new analyses for the CiC build (2026-11-04 panel follow-up).
(1) Stochastic-rejection model test (Valsorda random-drop, p_drop = 1/2).
(2) P3 permutation null, executed: Monte Carlo (pinned seed) + exact
    Poisson-binomial cross-check, on the two best partial matches.
(3) Per-seed invocation: +-1 hour narrow window at n = 1 (subset of the
    archived +-7 day search), run directly on the validated stream code.
Inputs: review-artifact/data/battery_results.json (frozen battery record).
"""
import json, math
from fractions import Fraction
import numpy as np

BAT = json.load(open('../data/battery_results.json'))
runs = BAT['rules']
v = {r: len(rd['viable_ns']) for r, rd in runs.items()}
out = {}

# ---------- (1) stochastic rejection ----------
ordinals = v  # published candidate is the last viable of each run -> ordinal = viable count
drops = sum(v.values()) - len(v)          # 189 skipped viable
acc = len(v)                              # 10 published
# H0: each viable independently dropped w.p. 1/2; published = first not dropped.
# Drops before 10th acceptance ~ NegBin: P(D >= 189) = P(Bin(189+10-1, .5) >= 189)
n = drops + acc - 1
p_negbin = float(sum(Fraction(math.comb(n, k), 2**n) for k in range(drops, n + 1)))
phat = drops / (drops + acc)
out['stochastic_rejection'] = {
    'viable_total': sum(v.values()), 'skipped': drops, 'published': acc,
    'ordinals_loose': v, 'phat_drop_mle': phat,
    'p_value_H0_p_drop_eq_0.5': p_negbin,
    'note': 'NegBin tail via exact rational binomial sum; float underflows to 0 below ~1e-308, reported as <1e-300 if 0.'}
if p_negbin == 0.0: out['stochastic_rejection']['p_value_H0_p_drop_eq_0.5'] = '<1e-300 (exact-rational sum underflows float)'

# ---------- (2) P3 permutation null ----------
rng = np.random.default_rng(20261104)
REPS = 100_000
vlist = np.array([v[r] for r in runs], dtype=float)
p_r = 1.0 / vlist
rules = list(next(iter(runs.values()))['matches'].keys())
match_mat = np.array([[1.0 if runs[r]['matches'][rule] else 0.0 for r in runs] for rule in rules])
# Under the null the published pick is uniform over each run's viable list, so a
# fixed rule pick matches run r w.p. 1/v_r, independently across runs (the runs
# share stream prefixes; the null is over selection labels, stated in text).
draws = (rng.random((REPS, len(vlist))) < p_r).astype(int)   # match indicator per rule-agnostic run draw
# per-rule match counts under null have the same distribution for every rule:
counts = draws.sum(axis=1)
def pois_binom_tail(probs, k):
    # exact P(X >= k), X = sum of independent Bernoulli(probs)
    dist = [Fraction(1)]
    for pr in probs:
        pr = Fraction(pr).limit_denominator(10**12)
        nd = [Fraction(0)] * (len(dist) + 1)
        for i, x in enumerate(dist):
            nd[i] += x * (1 - pr); nd[i + 1] += x * pr
        dist = nd
    return float(sum(dist[k:]))
obs = {rule: int(match_mat[i].sum()) for i, rule in enumerate(rules)}
p3 = {'replicates': REPS, 'pinned_seed': 20261104, 'per_run_match_prob': {r: 1.0 / v[r] for r in runs},
      'observed_matches': obs,
      'P_minHamming_ge_2_MC': float((counts >= 2).mean()),
      'P_minHamming_ge_2_exact': pois_binom_tail(list(p_r), 2),
      'P_stride3p0_ge_1_MC': float((counts >= 1).mean()),
      'P_stride3p0_ge_1_exact': pois_binom_tail(list(p_r), 1),
      'P_any_rule_matches_all_10_exact_bound': float(sum(np.prod(p_r) for _ in rules)),
      'MC_max_matches_seen': int(counts.max())}
out['p3_permutation_null'] = p3

# ---------- (3) per-seed narrow window ----------
a, c, MOD = 0x5DEECE66D, 0xB, 1 << 48
def stream_bytes(t, ncand):
    x = (t << 16) | 0x330E; out = []
    for _ in range(20 * ncand):
        x = (a * x + c) % MOD; out.append(x >> 40)
    return bytes(out)
T = 871_696_354
PUB = bytes.fromhex('C49D360886E704936A6678E1139D26B7819F7E90')
C876 = bytes.fromhex('50C71A63F911DB7B2F31618ECF609D37154437F9')
full = stream_bytes(T, 1842)
val = {'candidate_1842_matches_published': full[20*1841:20*1842] == PUB,
       'candidate_876_matches_archived': full[20*875:20*876] == C876}
hits = []
for t in range(T - 3600, T + 3601):
    s = stream_bytes(t, 1)
    if s == PUB: hits.append(('published', t))
    if s == C876: hits.append(('cand876', t))
out['per_seed_narrow_window'] = {'window': 't +- 3600 s around 871696354', 'timestamps_tested': 7201,
    'stream_validation': val, 'n1_hits': hits}
print(json.dumps(out, indent=1))
json.dump(out, open('round5_analyses_results.json', 'w'), indent=1)
