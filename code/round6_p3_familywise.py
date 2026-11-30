#!/usr/bin/env python3
"""Round-6 P3 calibration (Perplexity seat on 91ead40c, items M2/M3/M4).

Family-wise permutation calibration of the mundane-rule battery.
Null model (as frozen in P3, executed round 5, restated here): in each
run the published selection's label is drawn uniformly from that run's
viable list, independently across runs. A rule matches run r in a draw
iff the draw equals the rule's (fixed) pick in that run. Pick positions
are taken from the archived battery record (picks are candidate
numbers; positions are their indices in the run's viable list).

Family = the 11 candidate-explanation rules. R2 (reverse last-viable)
is EXCLUDED from the family on stated grounds: the enumeration lists
each run's candidates only up to its published one, so the last viable
candidate is the published one by construction of the lists; R2's pick
position is the last position in every run and its 10/10 match is a
tautology about the enumeration convention, not evidence. (Its
inclusion would change the full-match union bound from 6.1e-11 to
6.6e-11 and nothing else, since a tautology contributes no
look-elsewhere risk: it matches under every draw.)

Outputs:
 (a) per-fixed-rule exact Poisson-binomial tails (as round 5);
 (b) exact union bound for "some family rule matches all ten runs";
 (c) Monte Carlo (pinned seed 20261105, 1,000,000 replicates) of the
     JOINT draw: distribution of max_R count_R over the 11 rules,
     using the actual archived pick positions (this is the family-wise
     calibration of the observed best partial match, 2/10).
Inputs: review-artifact/data/battery_results.json (frozen record).
"""
import json
from fractions import Fraction
import numpy as np

BAT = json.load(open('/home/hatch/workspace/publication-gap-builds/crypto-tdsc-retarget/review-artifact/data/battery_results.json'))
runs = BAT['rules']
TAUT = 'R2_reverse_last_viable'
run_names = list(runs.keys())
v = {r: len(runs[r]['viable_ns']) for r in run_names}
# pick positions (0-based) in each run's viable list
pos = {}
for r in run_names:
    idx = {n: i for i, n in enumerate(runs[r]['viable_ns'])}
    # pick None = the rule selects no viable candidate in this run
    # (P-521 stride phases); sentinel -1 can never be drawn.
    pos[r] = {rule: (idx[pick] if pick is not None else -1)
              for rule, pick in runs[r]['picks'].items()}
family = [rule for rule in next(iter(runs.values()))['picks'] if rule != TAUT]
obs = {rule: sum(1 for r in run_names if runs[r]['matches'][rule]) for rule in family}
# sanity: matches must equal (pick position == last position)
for r in run_names:
    for rule in family:
        if pos[r][rule] >= 0:
            assert runs[r]['matches'][rule] == (pos[r][rule] == v[r] - 1), (r, rule)
        else:
            assert runs[r]['matches'][rule] is False, (r, rule)
assert all(pos[r][TAUT] == v[r] - 1 for r in run_names), "R2 pick is last by construction"

out = {'viable_counts': v, 'family_rules': family, 'observed_matches': obs,
       'excluded_tautology': TAUT}

# (a) exact per-rule tails with each rule's own pick pattern:
# match prob in run r is 1/v_r if the rule picks a candidate there,
# else 0 (round 5's rule-agnostic exact values are recovered for the
# rules with picks in all ten runs; the stride rules' P-521 entry
# corrects from 1/2 to 0).
def pois_binom_tail(probs, k):
    dist = [Fraction(1)]
    for pr in probs:
        nd = [Fraction(0)] * (len(dist) + 1)
        for i, x in enumerate(dist):
            nd[i] += x * (1 - pr); nd[i + 1] += x * pr
        dist = nd
    return float(sum(dist[k:]))
def rule_probs(rule):
    return [Fraction(1, v[r]) if pos[r][rule] >= 0 else Fraction(0) for r in run_names]
out['per_rule_exact'] = {
    rule: {'P_ge_observed': pois_binom_tail(rule_probs(rule), obs[rule]) if obs[rule] > 0 else 1.0,
           'P_ge_1': pois_binom_tail(rule_probs(rule), 1),
           'P_ge_2': pois_binom_tail(rule_probs(rule), 2),
           'P_matches_all_10': float(np.prod([float(x) for x in rule_probs(rule)]))}
    for rule in family}
out['fixed_rule_tail_P_ge_2_full_pattern'] = pois_binom_tail([Fraction(1, v[r]) for r in run_names], 2)

# (b) exact union bound, some family rule matches all ten
out['union_bound_any_family_rule_matches_all_10'] = sum(
    out['per_rule_exact'][rule]['P_matches_all_10'] for rule in family)
out['P_single_full_pattern_rule_matches_all_10'] = float(np.prod([1.0 / v[r] for r in run_names]))

# (c) joint Monte Carlo of the max-match statistic over the family
rng = np.random.default_rng(20261105)
REPS = 1_000_000
vlist = np.array([v[r] for r in run_names])
P = np.array([[pos[r][rule] for r in run_names] for rule in family])  # (11, 10)
draws = np.stack([rng.integers(0, vlist[j], size=REPS) for j in range(len(run_names))], axis=1)  # (REPS, 10)
counts = (draws[None, :, :] == P[:, None, :]).sum(axis=2)  # (11, REPS)
maxc = counts.max(axis=0)
out['MC'] = {'replicates': REPS, 'pinned_seed': 20261105,
             'P_max_ge_2': float((maxc >= 2).mean()),
             'P_max_ge_3': float((maxc >= 3).mean()),
             'P_max_ge_4': float((maxc >= 4).mean()),
             'P_max_eq_observed_2_or_more': float((maxc >= max(obs.values())).mean()),
             'max_seen': int(maxc.max()),
             'mean_max': float(maxc.mean())}
print(json.dumps(out, indent=1))
json.dump(out, open('/home/hatch/workspace/publication-gap-builds/crypto-tdsc-retarget/battery/cic-2026-11-04/round6/round6_p3_familywise_results.json', 'w'), indent=1)
