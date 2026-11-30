#!/usr/bin/env python3
"""Round 6, M6: step-9 evaluation of ONE Brainpool A.2 arrival.
Usage: round6_brainpool_count_one.py <curve_bits> <arrival_index>
Reads arrivals from round6_brainpool_replay_sim_results.json, computes
#E with PARI (cypari2) and evaluates the decidable step-9 conditions of
RFC 5639 Section 2.1/2.2: (4) #E prime; (2) #E != p (trace != 1);
(2.2.5) #E < p; (1) embedding (q-1)/ord_p(q) < 100, evaluated only when
#E is prime. The class-number condition (2.1 item 3) is NOT evaluated:
the RFC assigns its proof to [EBP]; no arrival is rejected on it.
Prints one JSON object on stdout.
"""
import json, sys, time

def main():
    L = int(sys.argv[1]); idx = int(sys.argv[2])
    sim = json.load(open("round6_brainpool_replay_sim_results.json"))
    arr = sim[str(L)]["arrivals"][idx]
    A = int(arr["A"], 16); B = int(arr["B"], 16)
    PARp = {160: "E95E4A5F737059DC60DFC7AD95B3D8139515620F",
            192: "C302F41D932A36CDA7A3463093D18DB78FCE476DE1A86297",
            224: "D7C134AA264366862A18302575D1D787B09F075797DA89F57EC8C0FF",
            256: "A9FB57DBA1EEA9BC3E660A909D838D726E3BF623D52620282013481D1F6E5377",
            320: "D35E472036BC4FB7E13C785ED201E065F98FCFA6F6F40DEF4F92B9EC7893EC28FCD412B1F1B32E27",
            384: "8CB91E82A3386D280F5D6F7E50E641DF152F7109ED5456B412B1DA197FB71123ACD3A729901D1A71874700133107EC53",
            512: "AADD9DB8DBE9C48B3FD4E6AE33C9FC07CB308DB3B3C9D20ED6639CCA703308717D4D9B009BC66842AECDA12AE6A380E62881FF2F2D82C68528AA6056583A48F3"}
    p = int(PARp[L], 16)
    from cypari2 import Pari
    pari = Pari()
    pari.allocatemem(2**31)
    t0 = time.time()
    E = pari.ellinit([0, 0, 0, A, B], p)
    N = int(E.ellcard())
    prime = bool(int(pari.isprime(N)))
    res = {"curve": L, "idx": idx, "oA": arr["oA"], "oB": arr["oB"],
           "published": arr["published"], "N": str(N), "prime": prime,
           "lt_p": N < p, "ne_p": N != p, "embedding_ok": None,
           "seconds": round(time.time() - t0, 2)}
    if prime:
        # embedding: l = ord of p mod N; condition (N-1)/l < 100
        try:
            l = int(pari.znorder(pari.Mod(p, N)))
            res["ord"] = str(l)
            res["embedding_ok"] = ((N - 1) // l) < 100 if (N - 1) % l == 0 else False
        except Exception as e:
            res["embedding_error"] = str(e)[:120]
    res["step9_pass"] = bool(prime and res["lt_p"] and res["ne_p"]
                             and (res["embedding_ok"] is True))
    print(json.dumps(res))

if __name__ == "__main__":
    main()
