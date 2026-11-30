#!/usr/bin/env python3
"""ADJUDICATION (battery test 23 counter-claim clause) — Perplexity CiC seat
countercheck vs our Result V (Brainpool).

Independent implementation of RFC 5639 Appendix A find_integer_2, written
from the RFC text fetched 2026-11-04 from rfc-editor.org:

  find_integer_2(s): v = floor((L-1)/160); w = L - 160*v - 1;
  h_0 = w rightmost bits of SHA-1(s); h_i = SHA-1((z+i) mod 2^160) for
  i = 1..v; x = h_0 || h_1 || ... || h_v (concatenation, left to right).

For L=256: v=1, w=95, F(s) = (SHA1(s) mod 2^95) * 2^160 + SHA1(s+1).

Checks, for every Brainpool curve:
  (1) STREAM OCCURRENCE: does find_integer_2(seed_ab + i) == A_pub for some
      i in [0, MAXI]? Same for B_pub. (Decides the manuscript sentence
      "neither value occurs anywhere in the documented seed's SHA-1 stream".)
  (2) At the found A offset for P-256: B at the next seed; B non-square
      mod p (A.2 step 7 predicate); discriminant != 0 (step 8).
  (3) A/B overlap mechanism: A mod 2^96 vs B >> 160 when B is at A_offset+1.
  (4) G reproduction for P-256: k = find_integer_2(seed after B);
      P = smallest-x point on E; G ?= k*P (x and y).
  (5) Steps 1-8-only simulation for P-256 (no step-9 security checks):
      where does the truncated procedure stop? (Explains the original
      audit's search-scope error.)
Published A/B/G values are the RFC 5639 Section 3 values (also in the
track's expansion/audit_cases.py, cross-checked there against the RFC).
"""
import hashlib, json, sys

def sha1_int(b: bytes) -> int:
    return int.from_bytes(hashlib.sha1(b).digest(), 'big')

def find_integer_2(seed: int, L: int) -> int:
    v = (L - 1) // 160
    w = L - 160 * v - 1
    x = sha1_int(seed.to_bytes(20, 'big')) & ((1 << w) - 1)
    for i in range(1, v + 1):
        zi = (seed + i) % (1 << 160)
        x = (x << 160) | sha1_int(zi.to_bytes(20, 'big'))
    return x

SEED_AB = {160: "2B7E151628AED2A6ABF7158809CF4F3C762E7160",
           192: "F38B4DA56A784D9045190CFEF324E7738926CFBE",
           224: "5F4BF8D8D8C31D763DA06C80ABB1185EB4F7C7B5",
           256: "757F5958490CFD47D7C19BB42158D9554F7B46BC",
           320: "ED55C4D79FD5F24D6613C31C3839A2DDF8A9A276",
           384: "BCFBFA1C877C56284DAB79CD4C2B3293D20E9E5E",
           512: "AF02AC60ACC93ED874422A52ECB238FEEE5AB6AD"}
# Published A, B per RFC 5639 Section 3 (hex). 160/192/224 from SEC 2 /
# RFC text; all values cross-checked against the track audit + RFC fetch.
A_PUB = {256: int("7D5A0975FC2C3057EEF67530417AFFE7FB8055C126DC5C6CE94A4B44F330B5D9", 16)}
B_PUB = {256: int("26DC5C6CE94A4B44F330B5D9BBD77CBF958416295CF7E1CE6BCCDC18FF8C07B6", 16)}
# Only P-256 values are hardcoded here: they are the counterchecked curve,
# and both the RFC Section 3 fetch and the track's expansion audit agree on
# them. The all-curve extension lives in brainpool_all_curves_search.py,
# which takes its A/B values from the RFC Section 3 fetch directly.

MAXI = 5000
out = {}

# ---- (1) decisive stream search, P-256 (values certain: RFC + track audit agree)
L = 256
s0 = int(SEED_AB[L], 16)
A_target, B_target = A_PUB[L], B_PUB[L]
foundA = foundB = None
for i in range(0, MAXI + 1):
    x = find_integer_2((s0 + i) % (1 << 160), L)
    if x == A_target and foundA is None:
        foundA = i
    if x == B_target and foundB is None:
        foundB = i
    if foundA is not None and foundB is not None:
        break
out["p256_stream_search"] = {"A_offset": foundA, "B_offset": foundB, "searched": f"0..{MAXI}"}
print("P-256 stream search: A at offset", foundA, "; B at offset", foundB, flush=True)

seedA = (s0 + foundA) % (1 << 160)
print("seed producing A:", "%040X" % seedA)
print("seed producing B:", "%040X" % ((s0 + foundB) % (1 << 160)))

# ---- (2) A.2 predicates at the found pair
p256 = 76884956397045344220809746629001649093037950200943055203735601445031516197751
A, B = A_target, B_target
def legendre(a, p): return pow(a % p, (p - 1) // 2, p)
out["p256_predicates"] = {
    "B_is_square_mod_p": legendre(B, p256) == 1,   # step 7 requires NON-square
    "disc_nonzero": (4 * A**3 + 27 * B**2) % p256 != 0,  # step 8
    "A_quartic_condition": None,
}
# step 3: -3 = A * Z^4 solvable? For p = 3 mod 4, fourth powers = squares.
c = (-3 * pow(A, -1, p256)) % p256
out["p256_predicates"]["A_quartic_condition"] = legendre(c, p256) == 1
print("predicates:", out["p256_predicates"], flush=True)

# ---- (3) overlap mechanism
if foundB == foundA + 1:
    out["overlap"] = {"A_mod_2^96": "%024X" % (A % (1 << 96)),
                      "B_shifted_160": "%024X" % (B >> 160),
                      "equal": (A % (1 << 96)) == (B >> 160)}
    print("overlap: A mod 2^96 =", out["overlap"]["A_mod_2^96"],
          "| B>>160 =", out["overlap"]["B_shifted_160"],
          "| equal:", out["overlap"]["equal"], flush=True)

# ---- (4) G reproduction: k at seed after B, smallest-x point
s_k = (s0 + foundB + 1) % (1 << 160)
k = find_integer_2(s_k, L)
def ec_add(P, Q, a, p):
    if P is None: return Q
    if Q is None: return P
    x1, y1 = P; x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0: return None
    if P == Q: lam = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p
    else: lam = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (lam * lam - x1 - x2) % p
    return (x3, (lam * (x1 - x3) - y1) % p)
def ec_mul(n, P, a, p):
    R = None
    while n:
        if n & 1: R = ec_add(R, P, a, p)
        P = ec_add(P, P, a, p); n >>= 1
    return R
# smallest x with x^3+Ax+B a quadratic residue (p = 3 mod 4 -> sqrt = a^((p+1)/4))
x = 0
while True:
    rhs = (x**3 + A * x + B) % p256
    if rhs == 0 or legendre(rhs, p256) == 1:
        y = pow(rhs, (p256 + 1) // 4, p256)
        break
    x += 1
P_pt = (x, y)
G = ec_mul(k, P_pt, A, p256)
GX = int("8BD2AEB9CB7E57CB2C4B482FFC81B7AFB9DE27E1E3BD23C23A4453BD9ACE3262", 16)
GY = int("547EF835C3DAC4FD97F8461A14611DC9C27745132DED8E545C1D54C72F046997", 16)
out["G_check"] = {"k_seed_offset": foundB + 1, "smallest_x": x,
                  "Gx_match": G is not None and G[0] == GX,
                  "Gy_match": G is not None and (G[1] == GY or (p256 - G[1]) % p256 == GY)}
print("G check:", out["G_check"], flush=True)

# ---- (5) steps 1-8 only simulation (the original audit's truncated reading)
def fourth_power_solvable(cval, p):
    return legendre(cval, p) == 1  # p = 3 mod 4
s = s0; inc = 0
while True:
    Aval = find_integer_2(s, L)
    if fourth_power_solvable((-3 * pow(Aval, -1, p256)) % p256, p256):
        break
    s = (s + 1) % (1 << 160); inc += 1
    if inc > 5000: break
firstA_offset = inc; firstA = Aval
s = (s + 1) % (1 << 160); inc += 1
binc = 0
while True:
    Bval = find_integer_2(s, L)
    if legendre(Bval, p256) != 1:
        break
    s = (s + 1) % (1 << 160); inc += 1; binc += 1
    if binc > 5000: break
out["steps1_8_only"] = {"first_A_offset": firstA_offset, "first_A_is_published": firstA == A_target,
                        "first_B_offset": inc, "first_B_is_published": Bval == B_target}
print("steps1-8 only:", out["steps1_8_only"], flush=True)

print(json.dumps(out, indent=1))
with open("brainpool_stream_search_results.json", "w") as f:
    json.dump(out, f, indent=1)
