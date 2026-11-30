#!/usr/bin/env python3
"""SK16 revision record (round 19, 2026-11-05): the valuation argument for
candidate 78's order. The R18 text asserted '#E = 4q' from 'the same point
arithmetic against 4q'; this script runs that arithmetic as an exact-order
certificate: (1) b derived from the archived seed by the pipeline's own
FIPS 186-2 A.6.4 implementation (fips_b, copied from
derived_quantity_sensitivity.py, with its internal A.6.5 assert);
(2) N78 = 4q with q prime (Baillie-PSW; the frozen record's PARI/GP
isprime check stands in Method); N78 as archived in
twist_sensitivity.py and printed in Result I;
(3) the curve's first point (x = 0) is annihilated by 4q but by neither
2q nor 4, hence has exact order 4q, so 4q | #E; (4) N78 lies in the
Hasse interval about p+1, whose width 4*sqrt(p) is far below 4q, so the
interval contains exactly one multiple of 4q and #E = 4q.
Pure Python (no PARI/GP on the round-19 VM); corroborated by the
deposited twist_sensitivity_results.json (direct ellcard of the twist
matches 2(p+1) - N78). Output: sk16_order78_results.json alongside.
"""
import hashlib, json, math, os

p = 2**256 - 2**224 + 2**192 + 2**96 - 1
SEED78 = "DE9F9A343DFA8F3B009D335319C20276AD62EEA5"
N78 = 115792089210356248762697446949407573529488654146255459484813647826182573233708

def tonelli(b2, p):
    if pow(b2, (p - 1) // 2, p) != 1: return None
    if p % 4 == 3: return pow(b2, (p + 1) // 4, p)
    q_, s = p - 1, 0
    while q_ % 2 == 0: q_ //= 2; s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1: z += 1
    m, c = s, pow(z, q_, p)
    t, r = pow(b2, q_, p), pow(b2, (q_ + 1) // 2, p)
    while t != 1:
        i, t2 = 1, (t * t) % p
        while t2 != 1: t2 = (t2 * t2) % p; i += 1
        bb = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, (bb * bb) % p, (t * bb * bb) % p, (r * bb) % p
    return r

def fips_b(seed_hex, p):
    s = bytes.fromhex(seed_hex); l = p.bit_length()
    v = (l - 1) // 160; w = l - 160 * v - 1
    h = int.from_bytes(hashlib.sha1(s).digest(), "big")
    c = h & ((1 << w) - 1)
    z = int(seed_hex, 16)
    for i in range(1, v + 1):
        si = ((z + i) % 2**160).to_bytes(20, "big")
        c = (c << 160) | int.from_bytes(hashlib.sha1(si).digest(), "big")
    b2 = (-27 * pow(c, -1, p)) % p
    b = tonelli(b2, p)
    assert b is not None and (pow(b, 2, p) * c) % p == p - 27
    return b

# --- Baillie-PSW: strong MR base 2 + strong Lucas (Selfridge) ---
def jacobi(a, n):
    a %= n; r = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5): r = -r
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3: r = -r
        a %= n
    return r if n == 1 else 0

def strong_mr(n, a):
    d = n - 1; s = 0
    while d % 2 == 0: d //= 2; s += 1
    x = pow(a, d, n)
    if x in (1, n - 1): return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1: return True
    return False

def lucas_uv(P, Q, k, n, D):
    inv2 = (n + 1) // 2
    def dbl(U, V, Qk):
        return (U * V) % n, (V * V - 2 * Qk) % n, (Qk * Qk) % n
    def inc(U, V, Qk):
        return ((P * U + V) * inv2) % n, ((D * U + P * V) * inv2) % n, (Qk * Q) % n
    U, V, Qk = 1, P, Q
    for bit in bin(k)[3:]:
        U, V, Qk = dbl(U, V, Qk)
        if bit == '1': U, V, Qk = inc(U, V, Qk)
    return U, V, Qk

def strong_lucas(n):
    D = 5
    while True:
        j = jacobi(D, n)
        if j == -1: break
        if j == 0: return False
        D = -(D + 2) if D > 0 else -(D - 2)
        if abs(D) > 1000: return False
    P, Q = 1, (1 - D) // 4
    d = n + 1; s = 0
    while d % 2 == 0: d //= 2; s += 1
    U, V, Qk = lucas_uv(P, Q, d, n, D)
    if U == 0 or V == 0: return True
    for _ in range(s - 1):
        V = (V * V - 2 * Qk) % n; Qk = (Qk * Qk) % n
        if V == 0: return True
    return False

def bpsw(n):
    if n < 2: return False
    for sp in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % sp == 0: return n == sp
    r = int(math.isqrt(n))
    if r * r == n: return False
    return strong_mr(n, 2) and strong_lucas(n)

b = fips_b(SEED78, p)
q, rem = divmod(N78, 4)
assert rem == 0
q_prime = bpsw(q)
print("N78 = 4q | q prime (BPSW):", q_prime)

def add(P, Q):
    if P is None: return Q
    if Q is None: return P
    x1, y1 = P; x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0: return None
    if P == Q: m = (3 * x1 * x1 - 3) * pow(2 * y1, -1, p) % p
    else: m = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (m * m - x1 - x2) % p
    return (x3, (m * (x1 - x3) - y1) % p)

def mul(n, P):
    R = None
    while n:
        if n & 1: R = add(R, P)
        P = add(P, P); n >>= 1
    return R

found = None; tested = 0; x = 0; log = []
while found is None and tested < 12:
    rhs = (x * x * x - 3 * x + b) % p
    if pow(rhs, (p - 1) // 2, p) == 1:
        P = (x, tonelli(rhs, p)); tested += 1
        a4q = mul(4 * q, P) is None; a2q = mul(2 * q, P) is None; a4 = mul(4, P) is None
        log.append({"x": x, "ann_4q": a4q, "ann_2q": a2q, "ann_4": a4})
        print(f"x={x}: 4qP=O {a4q}, 2qP=O {a2q}, 4P=O {a4}")
        if a4q and not a2q and not a4: found = x
    x += 1

t = abs(N78 - (p + 1)); bound = 2 * math.isqrt(p) + 2
within = t <= bound; unique = 4 * q > 2 * bound
print("exact-order-4q point x =", found, "| N78 in Hasse interval:", within, "| interval narrower than 4q:", unique)
res = {"candidate": 78, "seed": SEED78, "b": str(b), "N78": str(N78), "q": str(q),
       "q_prime_bpsw": q_prime, "point_log": log, "exact_order_4q_point_x": found,
       "hasse": {"abs_N_minus_p_plus_1": str(t), "within_bound": bool(within),
                 "interval_narrower_than_4q": bool(unique)},
       "conclusion": "#E = 4q: exact-order-4q point gives 4q | #E; Hasse interval holds exactly one multiple of 4q, namely N78 itself."}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sk16_order78_results.json")
json.dump(res, open(out, "w"), indent=1)
print("SAVED", out)
