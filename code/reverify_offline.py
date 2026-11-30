#!/usr/bin/env python3
"""Offline re-verification of dualverify2 shard rows with the fixed
verify_order (the in-driver version treated a composite trial-division
remainder as a prime divisor, producing false negatives only).
Reads dualverify2-shard*.jsonl, re-derives each ok row's curve from
(run, n), and re-runs point-arithmetic order verification against the
RECORDED ellcard value (no SEA recomputation). Writes
dualverify2-verified.jsonl with one row per ok input row:
{run, n, ellcard, verified_fixed}. Resumable: skips (run, n) already
present in the output."""
import json, os, sys
sys.argv = ["dualverify2_r9.py", "0"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dualverify2_r9.py")).read().split("gp = GPProc()")[0]
ns = {"__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "dualverify2_r9.py")}
exec(src, ns)
vp = ns["vp"]; verify_order = ns["verify_order"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dualverify2-verified.jsonl")
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        try:
            r = json.loads(line); done.add((r["run"], r["n"]))
        except Exception:
            pass
rows = []
for s in (0, 1, 2):
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"dualverify2-shard{s}.jsonl")
    if os.path.exists(f):
        for line in open(f):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("status") == "ok" and (r["run"], r["n"]) not in done:
                rows.append(r)
print(f"{len(rows)} rows to re-verify", flush=True)
fout = open(OUT, "a", buffering=1)
okc = vc = 0
for r in rows:
    run, n, N = r["run"], r["n"], int(r["ellcard"])
    when, total, p = vp.RUNS[run]
    t = vp.unix(when)
    seed = vp.candidate_seed(t, n)
    b = vp.fips_b_from_seed(seed, p, negate=(run == "P-224"))
    _ann, _def = verify_order(N, p, p - 3, b, seed)
    fout.write(json.dumps({"run": run, "n": n, "ellcard": r["ellcard"], "verified_fixed": _ann, "deficient": _def}) + "\n")
    v = _ann
    okc += 1; vc += 1 if v else 0
    if okc % 200 == 0:
        print(f"{okc} re-verified, {vc} verified", flush=True)
print(f"DONE {okc} re-verified, {vc} verified", flush=True)
