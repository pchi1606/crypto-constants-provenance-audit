#!/usr/bin/env python3
"""Seed -> b -> curve -> order -> viability pipeline for the crypto-forensics pilot.
Uses the FIPS 186-2 A.6.4/6.5 seed-to-b derivation (verified against P-256 lrand48
seed and P-192 Anthropic b). Order computation via PARI/GP (ellcard primary,
ellsea cross-check).
"""
import hashlib
import subprocess
import sys
from datetime import datetime, timezone

# --- Seed stream (verified, from reproduce_seeds.py) ---
def unix(when):
    return int(datetime.fromisoformat(when).replace(tzinfo=timezone.utc).timestamp())

def lrand48_stream(t, count):
    """Generate `count` lrand48 48-bit states from srand48(t)."""
    x = (t << 16) | 0x330E
    states = []
    for _ in range(count):
        x = (0x5DEECE66D * x + 0xB) % 2**48
        states.append(x)
    return states

def candidate_seed(t, n, per=20, shift=40, width=2):
    """Seed for candidate n (1-indexed) as hex string."""
    states = lrand48_stream(t, per * n)
    out = ""
    for i in range(per * (n - 1), per * n):
        out += "%0*X" % (width, states[i] >> shift)
    return out

# --- FIPS 186-2 A.6.4/6.5 seed -> b derivation (VERIFIED) ---
def _tonelli_shanks(b2, p):
    """General modular square root (Tonelli-Shanks). Returns None if b2 is
    a quadratic non-residue mod p. Fix 2026-10-21: the (p+1)/4 shortcut is
    valid only for p = 3 (mod 4); P-224's prime is 1 (mod 4), which made
    every P-224 candidate in the original enumeration an ERROR row."""
    if b2 % p == 0:
        return 0
    if pow(b2, (p - 1) // 2, p) != 1:
        return None
    if p % 4 == 3:
        return pow(b2, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c = s, pow(z, q, p)
    t, r = pow(b2, q, p), pow(b2, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 1, (t * t) % p
        while t2 != 1:
            t2 = (t2 * t2) % p
            i += 1
        bb = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, (bb * bb) % p, (t * bb * bb) % p, (r * bb) % p
    return r


def fips_b_from_seed(seed_hex, p, negate=False):
    """Derive curve coefficient b from 160-bit seed via FIPS 186-2.
    Returns b such that b^2 * c = -27 (mod p), where c is the FIPS expansion.
    Uses a = -3 (p-3). Raises AssertionError when -27/c is a non-residue
    (no such b exists; the driver records these as deterministic ERROR rows,
    as in the original enumeration). Root convention (pilot Fix 4, verified
    on the published seeds): principal Tonelli-Shanks root for nine runs;
    NEGATED root (b -> p - b) for P-224, whose published b is p - (TS root).
    The caller passes negate=True for the P-224 run.
    """
    s = bytes.fromhex(seed_hex)
    l = p.bit_length()
    v = (l - 1) // 160  # floor, the consistent reading
    w = l - 160 * v - 1
    if w <= 0 or w > 160:
        raise ValueError(f"Invalid w={w} for l={l}")
    h = int.from_bytes(hashlib.sha1(s).digest(), 'big')
    c = h & ((1 << w) - 1)  # w rightmost bits
    z = int(seed_hex, 16)
    for i in range(1, v + 1):
        si = ((z + i) % 2**160).to_bytes(20, 'big')
        c = (c << 160) | int.from_bytes(hashlib.sha1(si).digest(), 'big')
    # b^2 = -27 / c mod p ; general Tonelli-Shanks sqrt (fix 2026-10-21)
    b2 = (-27 * pow(c, -1, p)) % p
    b = _tonelli_shanks(b2, p)
    if b is None:
        raise AssertionError("FIPS verification failed")
    if negate:
        b = p - b
    # Verify (defense in depth)
    assert (pow(b, 2, p) * c) % p == p - 27, "FIPS verification failed"
    return b

# --- PARI/GP order computation ---
def pari_order(p, a, b, use_sea=False):
    """Compute #E(F_p) for y^2 = x^3 + ax + b via PARI ellcard (or ellsea)."""
    func = "ellsea" if use_sea else "ellcard"
    # a, b as integers; PARI needs them mod p
    cmd = f"E=ellinit([0,0,0,{a % p},{b % p}]*Mod(1,{p})); print({func}(E))"
    result = subprocess.run(
        ["gp", "-q"], input=cmd, capture_output=True, text=True, timeout=60
    )
    if result.returncode != 0:
        raise RuntimeError(f"PARI failed: {result.stderr}")
    return int(result.stdout.strip())

def order_prime_factors_info(N, p):
    """Determine viability: returns (q, h, is_viable_loose) where q=prime order factor.
    For V_loose: N = h*q, q prime, q != p, h <= 8.
    Strategy: trial divide to 1e6, then check if remainder is prime.
    """
    # Trial division to 1e6
    n = N
    h = 1
    d = 2
    # Simple trial division (optimized: only up to 1e6)
    import math
    limit = 10**6
    # Use small primes
    def primes_upto(n):
        sieve = [True] * (n + 1)
        sieve[0] = sieve[1] = False
        for i in range(2, int(n**0.5) + 1):
            if sieve[i]:
                for j in range(i*i, n+1, i):
                    sieve[j] = False
        return [i for i, x in enumerate(sieve) if x]
    small_primes = primes_upto(limit)
    for pr in small_primes:
        while n % pr == 0:
            n //= pr
            h *= pr
            if h > 8:  # Early exit for V_loose
                # But continue to get full h for reporting? No, just mark non-viable
                # Actually need to know if h<=8, so if h>8 we can stop
                pass
        if h > 8:
            break
        if pr * pr > n:
            break
    # Now n is the remaining cofactor (1, prime, or composite with factors > 1e6)
    if n == 1:
        # N was fully factored, h = N, q doesn't exist (N = h, no prime q)
        # This means N is 8-smooth and small? Actually if n==1, N = h (all small factors)
        # Then there's no large prime q. Not viable (need prime order q).
        return (None, h, False)
    # Check if n is prime via PARI
    cmd = f"print(isprime({n}))"
    result = subprocess.run(["gp", "-q"], input=cmd, capture_output=True, text=True, timeout=30)
    n_is_prime = int(result.stdout.strip()) == 1
    if n_is_prime:
        q = n
        # q != p, h <= 8
        viable = (q != p) and (h <= 8)
        return (q, h, viable)
    else:
        # n composite with factors > 1e6. h already > 8? Or h <= 8 but q composite.
        # If h <= 8 and n composite, then no prime q with h<=8. Not viable.
        # If h > 8, not viable anyway.
        return (None, h, False)

# --- Run definitions ---
P192 = 2**192 - 2**64 - 1
P224 = 2**224 - 2**96 + 1
P256 = 2**256 - 2**224 + 2**192 + 2**96 - 1
P384 = 2**384 - 2**128 - 2**96 + 2**32 - 1
P521 = 2**521 - 1
P239 = 2**239 - 2**143 - 2**95 + 2**47 - 1

RUNS = {
    "prime239v1": ("1997-05-15 15:49:03", 2185, P239),
    "prime239v2": ("1997-05-15 15:49:03", 2320, P239),
    "prime239v3": ("1997-05-15 15:49:03", 3048, P239),
    "prime192v2": ("1997-05-18 14:45:34", 6013, P192),
    "prime192v3": ("1997-05-18 14:45:34", 5228, P192),
    "P-192":      ("1997-05-18 14:45:34", 139, P192),
    "P-521":      ("1997-08-08 01:12:04", 1136, P521),
    "P-256":      ("1997-08-16 01:52:34", 1842, P256),
    "P-384":      ("1997-08-30 14:50:08", 2688, P384),
    "P-224":      ("1998-04-03 12:52:07", 7026, P224),
}

if __name__ == "__main__":
    # Quick test: verify P-256
    t = unix("1997-08-16 01:52:34")
    seed = candidate_seed(t, 1842)
    print(f"P-256 seed: {seed}")
    b = fips_b_from_seed(seed, P256)
    print(f"P-256 b: {hex(b)}")
    print(f"Expected: 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b")
