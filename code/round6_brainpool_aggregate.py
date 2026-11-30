#!/usr/bin/env python3
"""Round 6, M6: aggregate the step-9 counting JSONL shards into a
summary JSON (round6_brainpool_count_results.json), staged into the
artifact as data/round6_brainpool_count_results.json.
Per curve: arrivals evaluated, how many prior arrivals pass/fail each
decidable step-9 condition, and whether the final published pair's
ellcard order equals the published q (end-to-end check)."""
import glob, json

PUB_Q = {160: "E95E4A5F737059DC60DF5991D45029409E60FC09"}

recs = {}
for path in glob.glob("round6_brainpool_count_*.jsonl"):
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        recs[(r["curve"], r["idx"])] = r

sim = json.load(open("round6_brainpool_replay_sim_results.json"))
out = {}
for L in sorted({c for c, _ in recs}):
    arr = sim[str(L)]["arrivals"]
    mine = [recs[(L, i)] for i in range(len(arr)) if (L, i) in recs]
    prior = [r for r in mine if not r.get("published")]
    fin = [r for r in mine if r.get("published")]
    def cnt(rs, key, val=True):
        return sum(1 for r in rs if r.get(key) is val)
    s = {
        "arrivals_total": len(arr),
        "arrivals_evaluated": len(mine),
        "complete": len(mine) == len(arr),
        "prior_prime": cnt(prior, "prime"),
        "prior_composite": cnt(prior, "prime", False),
        "prior_step9_pass": cnt(prior, "step9_pass"),
        "prior_timeouts": cnt(prior, "timeout"),
        "prior_errors": sum(1 for r in prior if "error" in r),
        "final_published_pair_evaluated": len(fin) == 1,
    }
    if fin:
        s["final_N_equals_published_q"] = (
            fin[0].get("N") == str(int(PUB_Q[L], 16)))
        s["final_step9_pass"] = fin[0].get("step9_pass")
    # breakdown of failing conditions among prior arrivals
    fail_prime_only = sum(1 for r in prior
                          if r.get("prime") is False)
    prime_but = [r for r in prior if r.get("prime") is True]
    s["prior_prime_but_failed_other"] = [
        {"idx": r["idx"], "lt_p": r.get("lt_p"), "ne_p": r.get("ne_p"),
         "embedding_ok": r.get("embedding_ok")} for r in prime_but]
    s["prior_rejected_on_composite_order"] = fail_prime_only
    out[str(L)] = s
    print(L, s)

json.dump(out, open("round6_brainpool_count_results.json", "w"), indent=1)
print("written round6_brainpool_count_results.json")
