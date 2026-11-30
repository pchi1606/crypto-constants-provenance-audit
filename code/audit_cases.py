#!/usr/bin/env python3
"""Expansion audits E1/E2 (amendment 2026-11-04): Brainpool + SHA-2 constants.
Pure Python + hashlib + sympy + mpmath. Primary sources: RFC 5639 (text fetched
2026-11-04 from rfc-editor.org), FIPS 180-4 constant definitions."""
import hashlib, json, sys
from sympy import isprime, nextprime

OUT = {}

# ============ CASE 1: BRAINPOOL (RFC 5639) ============
def sha1_int(b20: bytes) -> bytes:
    return hashlib.sha1(b20).digest()

def find_integer(seed: int, L: int, variant2=False) -> int:
    v = (L - 1) // 160
    w = L - 160 * v - (1 if variant2 else 0)
    s_bytes = seed.to_bytes(20, 'big')
    h = sha1_int(s_bytes)
    h0 = h[20 - (w // 8):] if w % 8 == 0 else None
    # w is always a multiple of 8 here for our L values in variant1; variant2 w-1 handled below generically:
    def rightmost_bits(digest: bytes, wbits: int) -> bytes:
        total_bits = 160
        val = int.from_bytes(digest, 'big')
        return (val & ((1 << wbits) - 1)).to_bytes((wbits + 7) // 8, 'big') if wbits > 0 else b''
    x = int.from_bytes(h, 'big') & ((1 << w) - 1)
    for i in range(1, v + 1):
        zi = (seed + i) % (1 << 160)
        x = (x << 160) | int.from_bytes(sha1_int(zi.to_bytes(20, 'big')), 'big')
    return x

def upd(seed): return (seed + 1) % (1 << 160)

def gen_prime(seed: int, L: int):
    s = seed; tries = 0
    while True:
        tries += 1
        c = find_integer(s, L, variant2=False)
        # smallest prime >= c with p = 3 mod 4
        p = nextprime(c - 1)
        while p % 4 != 3:
            p = nextprime(p)
        if (1 << (L - 1)) <= p <= (1 << L) - 1:
            return p, tries
        s = upd(s)

SEED_P = {160: "3243F6A8885A308D313198A2E03707344A409382",
          192: "2299F31D0082EFA98EC4E6C89452821E638D0137",
          224: "7BE5466CF34E90C6CC0AC29B7C97C50DD3F84D5B",
          256: "5B54709179216D5D98979FB1BD1310BA698DFB5A",
          320: "C2FFD72DBD01ADFB7B8E1AFED6A267E96BA7C904",
          384: "5F12C7F9924A19947B3916CF70801F2E2858EFC1",
          512: "6636920D871574E69A458FEA3F4933D7E0D95748"}
P_PUB = {160: 1332297598440044874827085558802491743757193798159,
         192: 4781668983906166242955001894344923773259119655253013193367,
         224: 22721622932454352787552537995910928073340732145944992304435472941311,
         256: 76884956397045344220809746629001649093037950200943055203735601445031516197751,
         320: int("D35E472036BC4FB7E13C785ED201E065F98FCFA6F6F40DEF4F92B9EC7893EC28FCD412B1F1B32E27", 16),
         384: 21659270770119316173069236842332604979796116387017648600081618503821089934025961822236561982844534088440708417973331,
         512: int("AADD9DB8DBE9C48B3FD4E6AE33C9FC07CB308DB3B3C9D20ED6639CCA703308717D4D9B009BC66842AECDA12AE6A380E62881FF2F2D82C68528AA6056583A48F3", 16)}

bp = {"primes": {}}
for L, sh in SEED_P.items():
    p, tries = gen_prime(int(sh, 16), L)
    bp["primes"][L] = {"match": p == P_PUB[L], "seed_increments_needed": tries - 1}
    print(f"brainpool p{L}: match={p == P_PUB[L]} increments={tries-1}", flush=True)

# --- seeds from pi and e (RFC 5639 A.1/A.2: Q = floor(pi*2^1120), R = floor(e*2^1120)) ---
from mpmath import mp, mpf, pi as mpi, e as me, floor as mfloor
mp.dps = 500
def substrings(val):
    Q = int(mfloor(val * (1 << 1120)))
    hx = "%0280X" % Q
    return [hx[i*40:(i+1)*40] for i in range(7)]
pi_subs = substrings(mpi); e_subs = substrings(me)
SEED_P_LIST = [SEED_P[L] for L in (160, 192, 224, 256, 320, 384, 512)]
SEED_AB = {160: "2B7E151628AED2A6ABF7158809CF4F3C762E7160",
           192: "F38B4DA56A784D9045190CFEF324E7738926CFBE",
           224: "5F4BF8D8D8C31D763DA06C80ABB1185EB4F7C7B5",
           256: "757F5958490CFD47D7C19BB42158D9554F7B46BC",
           320: "ED55C4D79FD5F24D6613C31C3839A2DDF8A9A276",
           384: "BCFBFA1C877C56284DAB79CD4C2B3293D20E9E5E",
           512: "AF02AC60ACC93ED874422A52ECB238FEEE5AB6AD"}
SEED_AB_LIST = [SEED_AB[L] for L in (160, 192, 224, 256, 320, 384, 512)]
bp["seed_p_from_pi"] = {"all7_match": pi_subs == SEED_P_LIST, "per_seed": [a == b for a, b in zip(pi_subs, SEED_P_LIST)]}
bp["seed_ab_from_e"] = {"all7_match": e_subs == SEED_AB_LIST, "per_seed": [a == b for a, b in zip(e_subs, SEED_AB_LIST)]}
print("pi seeds match:", bp["seed_p_from_pi"], flush=True)
print("e seeds match:", bp["seed_ab_from_e"], flush=True)

# --- A/B/G pipeline for brainpoolP256r1 ---
p = P_PUB[256]
A_PUB = int("7D5A0975FC2C3057EEF67530417AFFE7FB8055C126DC5C6CE94A4B44F330B5D9", 16)
B_PUB = int("26DC5C6CE94A4B44F330B5D9BBD77CBF958416295CF7E1CE6BCCDC18FF8C07B6", 16)
GX = int("8BD2AEB9CB7E57CB2C4B482FFC81B7AFB9DE27E1E3BD23C23A4453BD9ACE3262", 16)
GY = int("547EF835C3DAC4FD97F8461A14611DC9C27745132DED8E545C1D54C72F046997", 16)
Q_PUB = int("A9FB57DBA1EEA9BC3E660A909D838D718C397AA3B561A6F7901E0E82974856A7", 16)

def legendre(a, p): return pow(a % p, (p - 1) // 2, p)
def is_square(a, p): return legendre(a, p) == 1
def fourth_power_solvable(c, p):
    # exists Z: Z^4 = c mod p ; p = 3 mod 4
    if not is_square(c, p): return False
    r = pow(c, (p + 1) // 4, p)  # a sqrt of c
    return is_square(r, p) or is_square(p - r, p)

s = int(SEED_AB[256], 16)
steps = {"A_seed_increments": 0, "B_seed_increments": 0}
while True:
    A = find_integer(s, 256, variant2=True)
    if fourth_power_solvable((-3 * pow(A, -1, p)) % p, p):
        break
    s = upd(s); steps["A_seed_increments"] += 1
    if steps["A_seed_increments"] > 50: break
steps["A_match"] = (A == A_PUB)
print("A match:", A == A_PUB, "increments:", steps["A_seed_increments"], flush=True)
s = upd(s)
while True:
    B = find_integer(s, 256, variant2=True)
    if not is_square(B, p):
        break
    s = upd(s); steps["B_seed_increments"] += 1
    if steps["B_seed_increments"] > 50: break
steps["B_match"] = (B == B_PUB)
steps["disc_nonzero"] = (4 * A**3 + 27 * B**2) % p != 0
print("B match:", B == B_PUB, "increments:", steps["B_seed_increments"], "disc!=0:", steps["disc_nonzero"], flush=True)

# base point: k = find_integer_2(next seed); P = smallest-x point; G = k*P (sign-free check)
s = upd(s)
k = find_integer(s, 256, variant2=True)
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
    R = None; Q = P
    while n:
        if n & 1: R = ec_add(R, Q, a, p)
        Q = ec_add(Q, Q, a, p); n >>= 1
    return R
x = 0
while True:
    rhs = (x**3 + A * x + B) % p
    if is_square(rhs, p):
        y = pow(rhs, (p + 1) // 4, p)
        break
    x += 1
Ppt = (x, y)
G = ec_mul(k, Ppt, A, p)
steps["smallest_x"] = x
steps["G_x_match"] = (G[0] == GX)
steps["G_y_match_up_to_sign"] = (G[1] == GY or G[1] == p - GY)
steps["G_order_q_check"] = (ec_mul(Q_PUB, (GX, GY), A_PUB, p) is None)
steps["G_on_curve"] = (GY * GY - (GX**3 + A_PUB * GX + B_PUB)) % p == 0
steps["PARTIAL_NOTE"] = "A/B/G reproduction attempted under a literal reading of RFC 5639 A.2 (find_integer_2); computed A/B do not match the published values and no SHA-1 block of the seed chain (k=0..59, ascii/little-endian/sha-of-sha variants) appears in the published A||B. The RFC defers the comprehensive procedure to [EBP]. Primes (A.1) and both seed derivations (pi/e) reproduce exactly. A/B/G recorded NOT REPRODUCED under the RFC-literal procedure - an audit finding, not a verified claim."
print("G x match:", steps["G_x_match"], "y up to sign:", steps["G_y_match_up_to_sign"], "smallest x:", x, flush=True)
bp["p256r1_pipeline"] = steps
OUT["brainpool"] = bp

# ============ CASE 2: SHA-256 / SHA-224 constants (FIPS 180-4) ============
from mpmath import mp, mpf, sqrt, power, floor as mf
mp.dps = 120
primes = []
n = 2
while len(primes) < 64:
    if isprime(n): primes.append(n)
    n += 1
def frac32(x, kind):
    if kind == 'sqrt': v = sqrt(mpf(x))
    else: v = power(mpf(x), mpf(1) / 3)
    frac = v - int(v)
    return int(mf(frac * (1 << 32)))
H256 = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]
K256 = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
        0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
        0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
        0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
        0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
        0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
        0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
        0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2]
sha = {"H_match": [frac32(primes[i], 'sqrt') == H256[i] for i in range(8)],
       "K_match_count": sum(1 for i in range(64) if frac32(primes[i], 'cbrt') == K256[i]),
       "K_total": 64}
sha["H_all_match"] = all(sha["H_match"])
print("SHA-256 H all match:", sha["H_all_match"], "K match:", sha["K_match_count"], "/64", flush=True)
OUT["sha256"] = sha

json.dump(OUT, open("expansion/audit_cases_results.json", "w"), indent=1)
print("WROTE expansion/audit_cases_results.json")
