#!/usr/bin/env python3
"""REG-CIC-3 — lattice corroboration of the nine non-P-256 runs' streams.

Extension of the validated P-256 HNP construction (review-artifact/code/
lll_recovery2.py, defs imported unchanged; P-256 application precedent:
lll_recovery_876_run.py / lll_recovery2_results.json) to the other nine runs.

Protocol per run (input discipline identical to the P-256 precedent):
  INPUT = the run's published seed bytes ONLY (public constants; sources:
  battery_results.json `transcription` for P-192/P-224/P-384/P-521, which
  the track's openssl_seeds.txt extraction had taken from OpenSSL's
  ec_curve.c; for the five X9.62 runs, whose seeds the track's extraction
  had not captured, the same authoritative source — OpenSSL ec_curve.c,
  master, fetched 2026-11-14 — read directly).
  1. Guard: A.6.4-derive b from the seed (archived pipeline) and check it
     equals the published b in the same ec_curve.c record (P-224 negated
     root per the pipeline convention). This ties the transcribed seed
     bytes to the published curve before any lattice work.
  2. recover() the stream state s0 at the published seed (K=16 lattice,
     verified against all 20 outputs, inside recover()).
  3. Walk back 20*(n-1)+1 steps (n = published index, archived record)
     to the initial state x0. Checks: low16(x0) == 0x330E (srand48 form);
     t_recovered = x0 >> 16 equals Anthropic's archived timestamp for
     the run (viability_pipeline.RUNS).
  4. Position check: walk forward from x0 over the full prefix and find
     every position k <= n whose 20-byte window equals the published
     seed; the position corroborates iff the match set is exactly {n}.
Control: the P-256 published seed is run through the identical path and
must reproduce the precedent (x0 = 0x33F507E2330E, t = 871,696,354,
walk-back 36,821 steps).
Outputs: one JSON per run in this directory + summary.json.
"""
import json, os, sys, time
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
TRACK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))  # PATH-REPAIR (2026-11-23 cycle, S6): three-up from records/lattice-2026-11-14/ is the track root, so review-artifact/code/lll_recovery2.py resolves against the real deposit
sys.path.insert(0, HERE)  # PATH-REPAIR (2026-11-23 cycle, S6): deposited viability_pipeline.py sits beside this driver in records/lattice-2026-11-14/
import viability_pipeline as vp

# --- import the validated recovery defs exactly as lll_recovery_876_run.py does ---
src = open(os.path.join(TRACK, "review-artifact/code/lll_recovery2.py")).read()
g = {}
exec(src.split("res = {}")[0], g)
recover, walk_back = g["recover"], g["walk_back"]
A_LCG, C_LCG, M_LCG = 0x5DEECE66D, 0xB, 1 << 48

def unix(when):
    return int(datetime.fromisoformat(when).replace(tzinfo=timezone.utc).timestamp())

# run -> (published seed hex [ec_curve.c], published b hex [ec_curve.c], when, n)
RUNS = {
    "P-192": ("3045AE6FC8422F64ED579528D38120EAE12196D5",
              "64210519E59C80E70FA7E9AB72243049FEB8DEECC146B9B1",
              "1997-05-18 14:45:34", 139),
    "P-224": ("BD71344799D5C7FCDC45B59FA3B9AB8F6A948BC5",
              "B4050A850C04B3ABF54132565044B0B7D7BFD8BA270B39432355FFB4",
              "1998-04-03 12:52:07", 7026),
    "P-384": ("A335926AA319A27A1D00896A6773A4827ACDAC73",
              "B3312FA7E23EE7E4988E056BE3F82D19181D9C6EFE8141120314088F5013875AC656398D8A2ED19D2A85C8EDD3EC2AEF",
              "1997-08-30 14:50:08", 2688),
    "P-521": ("D09E8800291CB85396CC6717393284AAA0DA64BA",
              "0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00",
              "1997-08-08 01:12:04", 1136),
    "prime192v2": ("31A92EE2029FD10D901B113E990710F0D21AC6B6",
                   "CC22D6DFB95C6B25E49C0D6364A4E5980C393AA21668D953",
                   "1997-05-18 14:45:34", 6013),
    "prime192v3": ("C469684435DEB378C4B65CA9591E2A5763059A2E",
                   "22123DC2395A05CAA7423DAECCC94760A7D462256BD56916",
                   "1997-05-18 14:45:34", 5228),
    "prime239v1": ("E43BB460F0B80CC0C0B075798E948060F8321B7D",
                   "6B016C3BDCF18941D0D654921475CA71A9DB2FB27D1D37796185C2942C0A",
                   "1997-05-15 15:49:03", 2185),
    "prime239v2": ("E8B4011604095303CA3B8099982BE09FCB9AE616",
                   "617FAB6832576CBBFED50D99F0249C3FEE58B94BA0038C7AE84C8C832F2C",
                   "1997-05-15 15:49:03", 2320),
    "prime239v3": ("7D7374168FFE3471B60A857686A19475D3BFA2FF",
                   "255705FA2A306654B1F4CB03D6A750A30C250102D4988717D9BA15AB6D3E",
                   "1997-05-15 15:49:03", 3048),
}
PRIMES = {"P-192": vp.P192, "P-224": vp.P224, "P-384": vp.P384, "P-521": vp.P521,
          "P-256-CONTROL": vp.P256,
          "prime192v2": vp.P192, "prime192v3": vp.P192,
          "prime239v1": vp.P239, "prime239v2": vp.P239, "prime239v3": vp.P239}

def positions_of_seed(x0, seed_bytes, upto_n):
    """All positions k <= upto_n whose 20-state window's top bytes equal the seed."""
    target = list(seed_bytes)
    hits, window = [], []
    x = x0
    for step in range(1, 20 * upto_n + 1):
        x = (A_LCG * x + C_LCG) % M_LCG
        window.append(x >> 40)
        if len(window) > 20:
            window.pop(0)
        if len(window) == 20 and window == target:
            hits.append(step // 20)
    return hits

def run_one(name, seed_hex, b_hex, when, n, tag):
    t_anth = unix(when)
    out = {"run": name, "published_seed": seed_hex, "published_index": n,
           "anthropic_timestamp": t_anth, "anthropic_timestamp_utc": when + " UTC"}
    # guard: seed -> b (A.6.4) must reproduce the published b
    try:
        b_der = vp.fips_b_from_seed(seed_hex, PRIMES[name], negate=(name == "P-224"))
        out["seed_derives_published_b"] = (b_der == int(b_hex, 16))
    except Exception as e:
        out["seed_derives_published_b"] = False
        out["b_check_error"] = str(e)[:120]
    y = [int(seed_hex[i:i + 2], 16) for i in range(0, 40, 2)]
    t0 = time.time()
    s0 = recover(y)
    out["recovery_seconds"] = round(time.time() - t0, 2)
    out["recovered"] = s0 is not None
    if s0 is not None:
        steps = 20 * (n - 1) + 1
        x0 = walk_back(s0, steps)
        out.update({"walkback_steps": steps,
                    "walkback_initial_state": hex(x0),
                    "low16_is_0x330E": (x0 & 0xFFFF) == 0x330E,
                    "t_recovered": x0 >> 16,
                    "timestamp_match": (x0 >> 16) == t_anth})
        hits = positions_of_seed(x0, y, n)
        out["seed_positions_in_prefix"] = hits
        out["position_match"] = (hits == [n])
    fn = os.path.join(HERE, f"lll_recovery_{tag}.json")
    json.dump(out, open(fn, "w"), indent=1)
    print(f"{name}: recovered={out['recovered']} b_ok={out.get('seed_derives_published_b')} "
          f"t_match={out.get('timestamp_match')} pos={out.get('seed_positions_in_prefix')}", flush=True)
    return out

summary = {}
# ---- control: P-256 precedent, identical path ----
ctl = run_one("P-256-CONTROL", "C49D360886E704936A6678E1139D26B7819F7E90",
              "5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B",
              "1997-08-16 01:52:34", 1842, "P-256_control")
# the control's b check needs the P-256 prime:
summary["control_P-256"] = ctl
print("control precedent match:", ctl.get("walkback_initial_state") == "0x33f507e2330e"
      and ctl.get("t_recovered") == 871696354 and ctl.get("walkback_steps") == 36821, flush=True)

for name, (seed, b, when, n) in RUNS.items():
    summary[name] = run_one(name, seed, b, when, n, name.replace("-", "").replace("prime", "prime"))
json.dump(summary, open(os.path.join(HERE, "summary.json"), "w"), indent=1)
print("DONE", flush=True)
