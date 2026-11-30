#!/usr/bin/env python3
"""Certificate / order-evidence entry point (added 2026-11-05, round 16).

Given a viable row (run + candidate number), report everything the
deposit carries for that row, and nothing it does not:

  * the row's entry in data/viable_set_manifest.json (viable position,
    published or skipped);
  * order evidence deposited for that exact row, where it exists
    (data/addendum_batch1.json headline rows; the two spot-check files'
    ellsea-agreement rows; data/sample_r9-verified.jsonl point-
    verification rows; data/dualverify2-verified.jsonl rows);
  * the ECPP certificate id for the row's prime factor q, when q is
    determinable from deposited evidence and present as a key in
    data/primecerts.json (certificates are keyed by q; `all_verified`
    is reported from that file's header).

For rows with no deposited per-row order record, the lookup says so:
their orders are established only by re-running the enumeration
(the regeneration tier; see CLAIM-TO-TEST-MAP.md). The deposit holds
no per-candidate file for all 31,625 candidates, by design and as
disclosed in the article's Data and Code Availability section.

Usage: python3 code/cert_lookup.py --run P-256 --candidate 876
"""
import argparse
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load(name):
    return json.loads((DATA / name).read_text())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--candidate", required=True, type=int)
    a = ap.parse_args()
    run, n = a.run, a.candidate

    man = load("viable_set_manifest.json")
    row = next((r for r in man["rows"]
                if r["run"] == run and r["candidate"] == n), None)
    if row is None:
        print(f"No viable row ({run}, {n}) in viable_set_manifest.json "
              f"({man['total_viable_rows']} rows). The candidate is either "
              "non-viable under V_loose or outside the ten runs; the "
              "deposit carries no per-candidate record for it.")
        return
    print(f"Row: run={run} candidate={n} "
          f"viable_position={row['viable_position']} "
          f"is_published={row['is_published']}")

    evidence = []
    batch = load("addendum_batch1.json")
    bkey = {( "P-256", 876): "n876", ("P-256", 1842): "n1842",
             ("P-192", 139): "P192_n139"}.get((run, n))
    q = None
    if bkey and bkey in batch:
        e = batch[bkey]
        evidence.append(
            f"addendum_batch1[{bkey}]: N={e['N']}, h={e['h']}, "
            f"ellcard/ellsea agree={e['agree']}, panel_4c={e['panel_4c']}")
        if e["h"] == 1:
            q = int(e["N"])
    for fname in ("spotcheck_enlarged_results.json",
                  "spotcheck_nonviable_results.json"):
        d = load(fname)
        for r in d["results"]:
            if r["run"] == run and r["n"] == n:
                evidence.append(
                    f"{fname}: archived_ellcard == ellsea "
                    f"(match={r['match']})")
    for fname in ("sample_r9-verified.jsonl", "dualverify2-verified.jsonl"):
        for line in (DATA / fname).read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("run") == run and r.get("n") == n:
                evidence.append(f"{fname}: {r}")
    if evidence:
        print("Order evidence deposited for this row:")
        for e in evidence:
            print("  -", e)
    else:
        print("Order evidence: none deposited for this exact row; its "
              "order is established by the regeneration tier "
              "(re-running the enumeration), as disclosed in the "
              "article's Data and Code Availability section.")

    certs = load("primecerts.json")
    if q is not None and str(q) in certs["certs"]:
        print(f"Certificate: primecerts.json key (certificate id) = {q} "
              f"(q = N, h = 1); file header all_verified="
              f"{certs['all_verified']}, gp_version={certs['gp_version']}.")
    elif q is not None:
        print("Certificate: this row's q is not a key in primecerts.json.")
    else:
        print("Certificate: the row's prime factor q is not determinable "
              "from deposited per-row evidence; after recomputing q, look "
              "it up directly as a key in data/primecerts.json "
              f"({certs['count']} certificates, all_verified="
              f"{certs['all_verified']}).")


if __name__ == "__main__":
    main()
