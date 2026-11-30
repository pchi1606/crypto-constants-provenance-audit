#!/usr/bin/env python3
"""Assemble data/viable_set_manifest.json from the frozen battery record.

The manifest is the compact per-candidate file for the candidates every
headline claim quantifies over: the 199 viable candidates of the ten
runs (189 skipped + the 10 published). It is assembled deterministically
from data/battery_results.json (frozen output of the enumeration); it
performs no order computations. The classifications of the remaining
31,426 non-viable candidates are NOT per-candidate archived; they are
regenerable only by re-running the enumeration pipeline (see
CLAIM-TO-TEST-MAP.md for the bounded reproducibility statement).

Run from the artifact root:  python3 code/make_viable_manifest.py
"""
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "battery_results.json"
OUT = ROOT / "data" / "viable_set_manifest.json"

raw = SRC.read_bytes()
bat = json.loads(raw)
rules = bat["rules"]

rows = []
per_run = {}
for run in bat["evaluable_runs"]:
    vns = rules[run]["viable_ns"]
    published = rules[run]["picks"]["R2_reverse_last_viable"]
    assert vns[-1] == published, (run, vns[-1], published)
    per_run[run] = {
        "viable_count": len(vns),
        "published_candidate": published,
        "skipped_viable": len(vns) - 1,
    }
    for pos, n in enumerate(vns, start=1):
        rows.append({
            "run": run,
            "candidate": n,
            "viable_position": pos,
            "is_published": n == published,
        })

manifest = {
    "description": (
        "Per-candidate manifest of the viable sets: one row per viable "
        "candidate (V_loose) across the ten runs, in stream order. "
        "Assembled from the frozen enumeration record by "
        "code/make_viable_manifest.py; no order computations are "
        "performed by the assembly. Per-candidate orders/cofactors for "
        "the picked and strict-tier candidates are in "
        "data/battery_results.json (strict_filter) and the skipped "
        "candidates' prime factors are certificated in "
        "data/primecerts.json (139 distinct prime values)."
    ),
    "source_file": "data/battery_results.json",
    "source_sha256": hashlib.sha256(raw).hexdigest(),
    "total_viable_rows": len(rows),
    "per_run": per_run,
    "rows": rows,
}
OUT.write_text(json.dumps(manifest, indent=1) + "\n")
print(f"wrote {OUT} with {len(rows)} rows")
