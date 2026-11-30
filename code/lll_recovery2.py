#!/usr/bin/env python3
"""Validated HNP-lattice recovery of an lrand48 stream state from the top 8 bits
of successive outputs (a candidate seed), then walk-back to the stream start.
Protocol: VALIDATE on a synthetic seed with known (t,n) first; only if the
synthetic recovery + walk-back succeeds is the method applied to the real
P-256 published seed. Inputs to the real run: the FIPS seed bytes ONLY."""
import json, time
from sympy import Matrix, ZZ
a = 0x5DEECE66D; c = 0xB; m = 1 << 48
K = 16           # outputs used
BND = 1 << 40    # z_i bound (low 40 bits unknown)

def states_from(t, total):
    x = (t << 16) | 0x330E; out = []
    for _ in range(total):
        x = (a * x + c) % m; out.append(x)
    return out

def recover(y):
    """y: list of top-bytes. Returns recovered s_0 (state at y[0]) or None."""
    A = [pow(a, i, m) for i in range(K)]
    C = [0] * K; s = 0
    for i in range(1, K):
        s = (a * s + c) % m; C[i] = s
    D = [ (A[i] * (y[0] << 40) + C[i] - (y[i] << 40)) % m for i in range(K) ]
    d = K + 1
    rows = []
    r0 = [0] * d; r0[0] = 1
    for i in range(1, K): r0[i] = A[i]
    rows.append(r0)
    for i in range(1, K):
        r = [0] * d; r[i] = -m; rows.append(r)
    rt = [0] * d
    for i in range(1, K): rt[i] = -D[i]
    rt[K] = BND
    rows.append(rt)
    L = Matrix(rows).T  # columns as basis? sympy lll works on rows of the matrix as basis vectors
    L = Matrix(rows)
    t0 = time.time()
    red = L.lll()
    print("  lll done in %.1fs" % (time.time() - t0), flush=True)
    for r in range(red.rows):
        v = [int(red[r, j]) for j in range(d)]
        if abs(v[K]) == BND:
            sgn = 1 if v[K] < 0 else -1   # combination used -b_t  => embed = -BND
            vv = [sgn * x for x in v] if v[K] > 0 else v
            # vv should be (2^8*z0, z_1..z_{K-1}, -BND) up to overall sign; normalize embed to -BND
            if vv[K] != -BND: vv = [-x for x in vv]
            if vv[K] != -BND: continue
            pass
            z0 = vv[0]
            if not (0 <= z0 < BND): continue
            s0 = (y[0] << 40) | z0
            # verify against ALL 20 outputs
            ok = True; x = s0
            yy = [s0 >> 40]
            for _ in range(19):
                x = (a * x + c) % m; yy.append(x >> 40)
            if yy == y[:20]: return s0
    return None

def walk_back(s0, steps):
    ainv = pow(a, -1, m); x = s0
    for _ in range(steps):
        x = ((x - c) * ainv) % m
    return x

res = {}
# ---- synthetic validation ----
t_star, n_star = 880000000, 25
sts = states_from(t_star, 20 * n_star)
seed_states = sts[20 * (n_star - 1): 20 * n_star]
y_syn = [x >> 40 for x in seed_states]
print("synthetic: recovering...", flush=True)
s0_syn = recover(y_syn + [0] * 0 if len(y_syn) >= 20 else y_syn)
res["synthetic"] = {"t": t_star, "n": n_star, "recovered": s0_syn is not None}
if s0_syn is not None:
    x0 = walk_back(s0_syn, 20 * (n_star - 1) + 1)
    res["synthetic"]["walkback_state_form_ok"] = (x0 >> 16) == t_star and (x0 & 0xFFFF) == 0x330E
    print("synthetic walkback:", hex(x0), res["synthetic"], flush=True)
# ---- real run only if synthetic fully validated ----
if res["synthetic"].get("walkback_state_form_ok"):
    seed = "C49D360886E704936A6678E1139D26B7819F7E90"  # FIPS 186 P-256 seed (published constant)
    y = [int(seed[i:i+2], 16) for i in range(0, 40, 2)]
    print("real: recovering...", flush=True)
    s0 = recover(y)
    res["real"] = {"recovered": s0 is not None}
    if s0 is not None:
        x0 = walk_back(s0, 20 * 1841 + 1)
        t_rec = x0 >> 16
        res["real"].update({"walkback_initial_state": hex(x0), "t_recovered": t_rec,
                            "low16_is_0x330E": (x0 & 0xFFFF) == 0x330E,
                            "t_matches_premise_871696354": t_rec == 871696354})
        print("real walkback:", res["real"], flush=True)
else:
    res["real"] = {"recovered": False, "reason": "synthetic validation failed; method not applied to the real seed"}
json.dump(res, open('expansion/lll_recovery2_results.json', 'w'), indent=1)
print(json.dumps(res, indent=1))
