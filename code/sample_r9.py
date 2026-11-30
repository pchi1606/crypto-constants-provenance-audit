#!/usr/bin/env python3
"""Round-9 enlarged stratified dual check of the non-viable bulk.
Design (committed here before running; mirrors the October 312-draw
design at ~3x scale): population = each run's candidates 1..published
minus the 199 archived V_loose-viable indices (data/
viable_set_manifest.json in the round-8 artifact). Stratified sample
without replacement per run, allocation proportional to the run's
non-viable count with a 40-per-run minimum, RNG random.Random(20261105).
Per draw: regenerate the candidate from the archived pipeline;
ellcard under PARI/GP 2.19.0 (persistent gp, 180 s watchdog; a
timeout is recorded as its own stratum and the gp restarts); classify
V_loose from the recomputed order (trial division to 1e6; gp isprime
on the remainder); verify the order by pure-Python point arithmetic
(fixed verify_order: annihilation at two deterministic points +
non-annihilation at every known prime divisor); ellsea additionally
when h <= 16 with prime remainder. A draw is a DISAGREEMENT if the
recomputed classification is viable (a flip), or point verification
fails, or ellsea != ellcard. Output: sample_r9-shard{s}.jsonl.
Usage: sample_r9.py <shard>  (same run partition as dualverify2).
"""
import json, os, random, sys, time, zipfile
sys.argv = ["dualverify2_r9.py", "0"]
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "dualverify2_r9.py")).read().split("gp = GPProc()")[0]
ns = {"__file__": os.path.join(HERE, "dualverify2_r9.py")}
exec(src, ns)
vp = ns["vp"]; GPProc = ns["GPProc"]; factor_small = ns["factor_small"]; verify_order = ns["verify_order"]

TRACK = os.path.expanduser("~/workspace/publication-gap-builds/crypto-tdsc-retarget")
z = zipfile.ZipFile(os.path.join(TRACK, "review-artifact-cic.zip"))
man = json.loads(z.read("data/viable_set_manifest.json"))
viable = {}
for r in man["rows"]:
    viable.setdefault(r["run"], set()).add(r["candidate"])

SHARDS = {0: ["prime192v2", "prime192v3", "P-192"],
          1: ["prime239v1", "prime239v2", "prime239v3", "P-224"],
          2: ["P-256", "P-384", "P-521"]}
shard = int(sys.argv[1]) if len(sys.argv) > 1 else 0
# NOTE: sys.argv was reset above for the exec; read the real shard from env fallback
shard = int(os.environ.get("R9SHARD", "0"))
runs = SHARDS[shard]

pop = {}
for run in runs:
    when, total, p = vp.RUNS[run]
    pop[run] = [n for n in range(1, total + 1) if n not in viable.get(run, set())]
TOTAL_POP = 31426
alloc = {}
for run in runs:
    alloc[run] = max(40, int(900 * len(pop[run]) / TOTAL_POP))
rng = random.Random(20261105)
draws = []
for run in runs:
    for n in rng.sample(pop[run], min(alloc[run], len(pop[run]))):
        draws.append((run, n))
rng.shuffle(draws)
print(f"shard {shard}: {len(draws)} draws; allocation {alloc}", flush=True)

ckpt = os.path.join(HERE, f"sample_r9-shard{shard}.jsonl")
done = set()
if os.path.exists(ckpt):
    for line in open(ckpt):
        try:
            r = json.loads(line); done.add((r["run"], r["n"]))
        except Exception:
            pass
gp = GPProc()
fout = open(ckpt, "a", buffering=1)
t0 = time.time(); cnt = 0
for run, n in draws:
    if (run, n) in done:
        continue
    when, total, p = vp.RUNS[run]
    t = vp.unix(when)
    seed = vp.candidate_seed(t, n)
    try:
        b = vp.fips_b_from_seed(seed, p, negate=(run == "P-224"))
    except AssertionError:
        fout.write(json.dumps({"run": run, "n": n, "class": "no-curve"}) + "\n")
        continue
    a = p - 3
    sent = f"S{run.replace('-','')}{n}"
    try:
        vals = gp.ask(f"E=ellinit([0,0,0,{a},{b}]*Mod(1,{p})); print(ellcard(E))", sent)
        card = int(vals[-1])
    except Exception as e:
        fout.write(json.dumps({"run": run, "n": n, "class": "timeout"}) + "\n")
        gp.close(); gp = GPProc(); continue
    h, rem, fac = factor_small(card)
    ispr = None
    if rem > 1 and h <= 16:
        try:
            ip = gp.ask(f"print(isprime({rem}))", sent + "P"); ispr = int(ip[-1])
        except Exception:
            ispr = None
    viable_now = bool(card != p and rem > 1 and h <= 8 and ispr == 1)
    ver = verify_order(card, p, a, b, seed)
    sea = None; sea_agree = None
    if h <= 16 and ispr == 1:
        try:
            sv_ = gp.ask("print(ellsea(E))", sent + "S", timeout=300)
            sea = int(sv_[-1]); sea_agree = (sea == card)
        except Exception:
            sea = "timeout"
    disagree = viable_now or (not ver) or (sea_agree is False)
    fout.write(json.dumps({"run": run, "n": n, "class": "checked", "ellcard": str(card),
                           "viable_flip": viable_now, "verified": ver,
                           "ellsea": (str(sea) if sea is not None else None),
                           "sea_agree": sea_agree, "disagree": disagree}) + "\n")
    cnt += 1
    if cnt % 50 == 0:
        print(f"shard {shard}: {cnt} checked, {time.time()-t0:.0f}s", flush=True)
gp.close()
print(f"shard {shard}: DONE {cnt} checked in {time.time()-t0:.0f}s", flush=True)
