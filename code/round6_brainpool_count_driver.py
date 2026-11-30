#!/usr/bin/env python3
"""Round 6, M6: driver for step-9 counting of Brainpool arrivals.
Usage: round6_brainpool_count_driver.py <curve_bits> <timeout_s>
Processes every arrival (including the final published pair as an
end-to-end check) in index order, one subprocess per arrival with a
hard timeout, appending one JSON line per arrival to
round6_brainpool_count_<curve>.jsonl. Resumable: skips indices already
present in the output file. An arrival whose count times out is
recorded as {"timeout": true} and the driver moves on.
"""
import json, os, subprocess, sys

def main():
    L = sys.argv[1]; timeout = int(sys.argv[2])
    start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    end = int(sys.argv[4]) if len(sys.argv) > 4 else None
    tag = sys.argv[5] if len(sys.argv) > 5 else ""
    out_path = f"round6_brainpool_count_{L}{tag}.jsonl"
    done = set()
    if os.path.exists(out_path):
        for line in open(out_path):
            try:
                done.add(json.loads(line)["idx"])
            except Exception:
                pass
    sim = json.load(open("round6_brainpool_replay_sim_results.json"))
    n = len(sim[L]["arrivals"])
    if end is None:
        end = n
    with open(out_path, "a") as out:
        for idx in range(start, min(end, n)):
            if idx in done:
                continue
            try:
                r = subprocess.run(
                    ["/tmp/parivenv/bin/python",
                     "round6_brainpool_count_one.py", L, str(idx)],
                    capture_output=True, text=True, timeout=timeout)
                lines = [ln for ln in r.stdout.strip().splitlines()
                         if ln.startswith("{")]
                if lines:
                    rec = json.loads(lines[-1])
                else:
                    rec = {"curve": int(L), "idx": idx,
                           "error": (r.stderr or "")[-200:]}
            except subprocess.TimeoutExpired:
                rec = {"curve": int(L), "idx": idx, "timeout": True}
            out.write(json.dumps(rec) + "\n")
            out.flush()
            print(L, idx, rec.get("prime"), rec.get("step9_pass"),
                  rec.get("seconds"), flush=True)
    print("driver done", L, flush=True)

if __name__ == "__main__":
    main()
