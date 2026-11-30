#!/usr/bin/env python3
"""Aggregate dualverify2 shard output + offline re-verification, and
compare per-run V_loose outcomes against Supplement Table S1 (parsed
from supplement.tex at runtime — no transcribed numbers).
Writes dualverify2-summary.json and prints a compact report."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SUPP = os.path.expanduser("~/workspace/publication-gap-builds/crypto-tdsc-retarget/manuscript/cic/supplement.tex")

src = open(SUPP).read()
i = src.index("The completed enumeration")
seg = src[i:i + 7000]
s1 = {}
for m in re.finditer(r"([A-Za-z][A-Za-z0-9-]*)\s*&\s*([\d,]+)\s*&\s*([\d,]+)\s*&\s*([\d,]+)\s*&\s*([\d,]+)\s*&\s*([\d,]+)\s*&\s*([\d,]+)", seg):
    run = m.group(1)
    s1[run] = {"candidates": int(m.group(2).replace(",", "")),
               "published": int(m.group(3).replace(",", "")),
               "loose_first": int(m.group(4).replace(",", "")),
               "loose_skips": int(m.group(5).replace(",", "")),
               "strict_first": int(m.group(6).replace(",", "")),
               "strict_skips": int(m.group(7).replace(",", ""))}

rows = {}
for s in (0, 1, 2):
    f = os.path.join(HERE, f"dualverify2-shard{s}.jsonl")
    if os.path.exists(f):
        for line in open(f):
            try:
                r = json.loads(line)
            except Exception:
                continue
            rows.setdefault((r["run"], r["n"]), r)  # first write wins per key (resume appends retries after gperror only)
verified = {}
vf = os.path.join(HERE, "dualverify2-verified.jsonl")
if os.path.exists(vf):
    for line in open(vf):
        try:
            r = json.loads(line); verified[(r["run"], r["n"])] = r["verified_fixed"]
        except Exception:
            pass

per_run = {}
for run, meta in s1.items():
    rs = [r for (ru, n), r in rows.items() if ru == run]
    ok = [r for r in rs if r["status"] == "ok"]
    err = [r for r in rs if r["status"] == "error"]
    pend = [r for r in rs if r["status"] in ("timeout", "gperror")]
    viable_idx = sorted(r["n"] for r in ok if r["viable_loose"])
    complete = len(ok) + len(err) >= meta["candidates"]
    agree_sea = [r for r in ok if r.get("sea_agree") is not None]
    per_run[run] = {
        "candidates": meta["candidates"],
        "rows_ok": len(ok), "rows_error": len(err), "rows_pending_retry": len(pend),
        "complete": complete,
        "viable_found": viable_idx,
        "s1_loose_viable_count": meta["loose_skips"] + 1,
        "s1_loose_first": meta["loose_first"],
        "viable_count_match": (len(viable_idx) == meta["loose_skips"] + 1) if complete else None,
        "viable_first_match": (viable_idx and viable_idx[0] == meta["loose_first"]) if complete else None,
        "point_verified": sum(1 for r in ok if verified.get((run, r["n"]), r.get("verified"))),
        "point_verification_failures": [r["n"] for r in ok if not verified.get((run, r["n"]), r.get("verified"))],
        "ellsea_checked": len(agree_sea),
        "ellsea_disagreements": [r["n"] for r in agree_sea if not r["sea_agree"]],
    }
summary = {"per_run": per_run,
           "totals": {"ok": sum(v["rows_ok"] for v in per_run.values()),
                      "error": sum(v["rows_error"] for v in per_run.values()),
                      "derivable": sum(v["candidates"] for v in per_run.values()) - sum(v["rows_error"] for v in per_run.values()),
                      "candidates": sum(v["candidates"] for v in per_run.values())}}
json.dump(summary, open(os.path.join(HERE, "dualverify2-summary.json"), "w"), indent=1)
for run, v in per_run.items():
    print(f"{run}: ok={v['rows_ok']} err={v['rows_error']} pend={v['rows_pending_retry']} complete={v['complete']} "
          f"viable={len(v['viable_found'])}/{v['s1_loose_viable_count']} match={v['viable_count_match']} "
          f"ptverified={v['point_verified']} ptfail={len(v['point_verification_failures'])} sea={v['ellsea_checked']} seadis={len(v['ellsea_disagreements'])}")
print("TOTALS:", summary["totals"])
