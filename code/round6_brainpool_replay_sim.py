#!/usr/bin/env python3
"""Round 6, M6: ordered simulation of RFC 5639 A.2 steps 1-8 for all seven
Brainpool curves. Cheap stage: SHA-1 stream + Legendre predicates only.
Records every rejection (step 3 quartic condition, step 7 B-square,
step 8 discriminant) with its seed offset, and the ordered list of
(A,B) pairs that ARRIVE at step 9 (pass steps 3, 7, 8). The final arrival
must be the published pair at the Table S2 offsets; that is the
self-validation of the transcription and of the step bookkeeping.
Step-9 point counting is a separate stage (round6_brainpool_count.py).
Parameters transcribed from RFC 5639 Section 3 via the artifact code
(review-artifact/code/brainpool_recheck/brainpool_all_curves_search.py).
"""
import hashlib, json, sys

def sha1_int(b: bytes) -> int:
    return int.from_bytes(hashlib.sha1(b).digest(), 'big')

def fi2(seed: int, L: int) -> int:
    v = (L - 1) // 160
    w = L - 160 * v - 1
    x = sha1_int(seed.to_bytes(20, 'big')) & ((1 << w) - 1)
    for i in range(1, v + 1):
        x = (x << 160) | sha1_int(((seed + i) % (1 << 160)).to_bytes(20, 'big'))
    return x

SEED_AB = {160: "2B7E151628AED2A6ABF7158809CF4F3C762E7160",
           192: "F38B4DA56A784D9045190CFEF324E7738926CFBE",
           224: "5F4BF8D8D8C31D763DA06C80ABB1185EB4F7C7B5",
           256: "757F5958490CFD47D7C19BB42158D9554F7B46BC",
           320: "ED55C4D79FD5F24D6613C31C3839A2DDF8A9A276",
           384: "BCFBFA1C877C56284DAB79CD4C2B3293D20E9E5E",
           512: "AF02AC60ACC93ED874422A52ECB238FEEE5AB6AD"}
PAR = {
 160: dict(p="E95E4A5F737059DC60DFC7AD95B3D8139515620F",
           A="340E7BE2A280EB74E2BE61BADA745D97E8F7C300",
           B="1E589A8595423412134FAA2DBDEC95C8D8675E58"),
 192: dict(p="C302F41D932A36CDA7A3463093D18DB78FCE476DE1A86297",
           A="6A91174076B1E0E19C39C031FE8685C1CAE040E5C69A28EF",
           B="469A28EF7C28CCA3DC721D044F4496BCCA7EF4146FBF25C9"),
 224: dict(p="D7C134AA264366862A18302575D1D787B09F075797DA89F57EC8C0FF",
           A="68A5E62CA9CE6C1C299803A6C1530B514E182AD8B0042A59CAD29F43",
           B="2580F63CCFE44138870713B1A92369E33E2135D266DBB372386C400B"),
 256: dict(p="A9FB57DBA1EEA9BC3E660A909D838D726E3BF623D52620282013481D1F6E5377",
           A="7D5A0975FC2C3057EEF67530417AFFE7FB8055C126DC5C6CE94A4B44F330B5D9",
           B="26DC5C6CE94A4B44F330B5D9BBD77CBF958416295CF7E1CE6BCCDC18FF8C07B6"),
 320: dict(p="D35E472036BC4FB7E13C785ED201E065F98FCFA6F6F40DEF4F92B9EC7893EC28FCD412B1F1B32E27",
           A="3EE30B568FBAB0F883CCEBD46D3F3BB8A2A73513F5EB79DA66190EB085FFA9F492F375A97D860EB4",
           B="520883949DFDBC42D3AD198640688A6FE13F41349554B49ACC31DCCD884539816F5EB4AC8FB1F1A6"),
 384: dict(p="8CB91E82A3386D280F5D6F7E50E641DF152F7109ED5456B412B1DA197FB71123ACD3A729901D1A71874700133107EC53",
           A="7BC382C63D8C150C3C72080ACE05AFA0C2BEA28E4FB22787139165EFBA91F90F8AA5814A503AD4EB04A8C7DD22CE2826",
           B="04A8C7DD22CE28268B39B55416F0447C2FB77DE107DCD2A62E880EA53EEB62D57CB4390295DBC9943AB78696FA504C11"),
 512: dict(p="AADD9DB8DBE9C48B3FD4E6AE33C9FC07CB308DB3B3C9D20ED6639CCA703308717D4D9B009BC66842AECDA12AE6A380E62881FF2F2D82C68528AA6056583A48F3",
           A="7830A3318B603B89E2327145AC234CC594CBDD8D3DF91610A83441CAEA9863BC2DED5D5AA8253AA10A2EF1C98B9AC8B57F1117A72BF2C7B9E7C1AC4D77FC94CA",
           B="3DF91610A83441CAEA9863BC2DED5D5AA8253AA10A2EF1C98B9AC8B57F1117A72BF2C7B9E7C1AC4D77FC94CADC083E67984050B75EBAE5DD2809BD638016F723"),
}
EXPECTED = {160: (282, 285), 192: (1254, 1255), 224: (1344, 1347),
            256: (1941, 1942), 320: (2222, 2227), 384: (5653, 5655),
            512: (1871, 1872)}

def legendre(a, p):
    return pow(a % p, (p - 1) // 2, p)

def simulate(L):
    d = {k: int(v, 16) for k, v in PAR[L].items()}
    p, Apub, Bpub = d["p"], d["A"], d["B"]
    s0 = int(SEED_AB[L], 16)
    log = {"curve": L, "step3_rejects": [], "step7_rejects": [],
           "step8_rejects": [], "arrivals": []}
    o = 0
    while True:
        A = fi2((s0 + o) % (1 << 160), L)
        # step 3: -3 = A Z^4 solvable  <=>  legendre(-3 * A^-1) == 1 (p = 3 mod 4)
        if A == 0 or legendre((-3 * pow(A, -1, p)) % p, p) != 1:
            log["step3_rejects"].append(o)
            o += 1
            continue
        oA = o
        o += 1
        while True:
            B = fi2((s0 + o) % (1 << 160), L)
            if legendre(B, p) == 1:            # step 7: B a square -> next B
                log["step7_rejects"].append(o)
                o += 1
                continue
            if (4 * A**3 + 27 * B**2) % p == 0:  # step 8 -> restart at step 1
                log["step8_rejects"].append(o)
                o += 1
                break
            log["arrivals"].append({"oA": oA, "oB": o,
                                    "A": "%X" % A, "B": "%X" % B,
                                    "published": (A == Apub and B == Bpub)})
            o += 1
            break
        if log["arrivals"] and log["arrivals"][-1]["published"]:
            break
        if o > 20000:
            raise RuntimeError(f"curve {L}: runaway simulation")
    fin = log["arrivals"][-1]
    log["final_offsets"] = (fin["oA"], fin["oB"])
    log["expected_offsets"] = EXPECTED[L]
    log["offsets_match"] = (tuple(log["final_offsets"]) == EXPECTED[L])
    log["n_step3"] = len(log["step3_rejects"])
    log["n_step7"] = len(log["step7_rejects"])
    log["n_step8"] = len(log["step8_rejects"])
    log["n_arrivals_prior"] = len(log["arrivals"]) - 1
    log["total_offsets_consumed"] = fin["oB"] + 1
    return log

out = {}
for L in (160, 192, 224, 256, 320, 384, 512):
    r = simulate(L)
    out[L] = r
    print(L, "offsets", r["final_offsets"], "match", r["offsets_match"],
          "| step3", r["n_step3"], "step7", r["n_step7"], "step8", r["n_step8"],
          "| arrivals prior to published:", r["n_arrivals_prior"], flush=True)

with open("round6_brainpool_replay_sim_results.json", "w") as f:
    json.dump(out, f, indent=1)
print("done")
