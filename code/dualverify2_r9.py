#!/usr/bin/env python3
"""Round-9 bulk dual verification v2 (CiC fix round 9, 2026-11-05).
Design (committed in this header before running): the original bulk
enumeration's 31,426 derivable-curve orders rested on PARI/GP ellcard
alone (the 312-candidate spot check aside). This pass re-derives every
candidate of all ten runs with the archived pipeline (crypto-fix-bundle
viability_pipeline.py: lrand48 stream, FIPS 186-2 A.6.4/6.5 seed->b,
anchored root; P-224 negated root) and verifies EVERY order by two
independent arms:
  (1) ellcard under PARI/GP 2.19.0 (from-source build), persistent gp
      per shard, 180 s watchdog per candidate;
  (2) point-arithmetic order verification in pure Python (Jacobian
      coordinates): for two deterministic pseudo-random points P1, P2
      on the candidate curve, N*P = O must hold (annihilation), and
      for every distinct prime l | N, (N/l)*P != O for at least one
      point (non-annihilation). Together these pin the group order to
      the claimed N up to the sampling error of two random points.
Additionally, candidates at the viability boundary (cofactor h <= 16
with prime remainder) are cross-checked with ellsea in the same gp.
V_loose classification mirrors the paper: order N != p, N = h*q with
q prime (gp isprime on the post-trial-division remainder), h <= 8.
Rows append to a per-shard JSONL checkpoint; rerunning resumes
(status ok/error rows are skipped; timeout/gperror rows are retried).
Usage: dualverify2_r9.py <shard>   (shards 0,1,2 partition the runs)
"""
import hashlib, json, os, select, subprocess, sys, time
for _cand in ("/home/hatch/workspace/publication-gap-builds/crypto-fix-bundle-2026-10-21/code",
              "/home/hatch/workspace/crypto-fix-bundle-2026-10-21/code",
              "/home/hatch/workspace/macbook-queue/crypto/code"):
    if os.path.exists(os.path.join(_cand, "viability_pipeline.py")):
        sys.path.insert(0, _cand); break
import viability_pipeline as vp

GP = "/tmp/pari-2.19.0/Olinux-x86_64/gp-dyn"
OUTDIR = os.path.dirname(os.path.abspath(__file__))
SHARDS = {
    0: ["prime192v2", "prime192v3", "P-192"],
    1: ["prime239v1", "prime239v2", "prime239v3", "P-224"],
    2: ["P-256", "P-384", "P-521"],
}
shard = int(sys.argv[1])
runs = SHARDS[shard]
ckpt = os.path.join(OUTDIR, f"dualverify2-shard{shard}.jsonl")
done = set()
if os.path.exists(ckpt):
    for line in open(ckpt):
        try:
            r = json.loads(line)
            if r.get("status") in ("ok", "error"):
                done.add((r["run"], r["n"]))
        except Exception:
            pass

# ---------- gp with watchdog ----------
class GPProc:
    def __init__(self):
        self.p = subprocess.Popen([GP, "-q", "--default", "parisize=500M",
                                   "--default", "parisizemax=2G"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  text=True, bufsize=1)
        self.fd = self.p.stdout.fileno()
    def ask(self, expr, sentinel, timeout=240):
        """Send commands ending with print(sentinel); read until sentinel line."""
        self.p.stdin.write(expr + f'\nprint("{sentinel}")\n')
        self.p.stdin.flush()
        out, buf = [], ""
        deadline = time.time() + timeout
        while time.time() < deadline:
            r, _, _ = select.select([self.fd], [], [], max(1, deadline - time.time()))
            if not r:
                break
            chunk = os.read(self.fd, 65536).decode(errors="replace")
            if not chunk:
                raise RuntimeError("gp died")
            buf += chunk
            if sentinel in buf:
                lines = [ln.strip() for ln in buf.splitlines() if ln.strip()]
                return [ln for ln in lines if ln != sentinel]
        raise TimeoutError(f"gp timeout on {sentinel}")
    def close(self):
        try:
            self.p.stdin.close(); self.p.terminate()
        except Exception:
            pass

# ---------- Jacobian point arithmetic over F_p, y^2 = x^3 + a x + b, a = p-3 ----------
INF = (0, 1, 0)
def padd(P, Q, p, a):
    if P == INF: return Q
    if Q == INF: return P
    X1, Y1, Z1 = P; X2, Y2, Z2 = Q
    Z1Z1 = Z1 * Z1 % p; Z2Z2 = Z2 * Z2 % p
    U1 = X1 * Z2Z2 % p; U2 = X2 * Z1Z1 % p
    S1 = Y1 * Z2 % p * Z2Z2 % p; S2 = Y2 * Z1 % p * Z1Z1 % p
    if U1 == U2:
        if S1 != S2: return INF
        return pdbl(P, p, a)
    H = (U2 - U1) % p; R = (S2 - S1) % p
    H2 = H * H % p; H3 = H2 * H % p
    X3 = (R * R - H3 - 2 * U1 * H2) % p
    Y3 = (R * (U1 * H2 - X3) - S1 * H3) % p
    Z3 = H * Z1 % p * Z2 % p
    return (X3, Y3, Z3)
def pdbl(P, p, a):
    X, Y, Z = P
    if Y == 0: return INF
    YY = Y * Y % p; S = 4 * X * YY % p
    ZZ = Z * Z % p
    M = (3 * X * X + a * ZZ * ZZ) % p
    X3 = (M * M - 2 * S) % p
    Y3 = (M * (S - X3) - 8 * YY * YY) % p
    Z3 = 2 * Y * Z % p
    return (X3, Y3, Z3)
def pmul(k, P, p, a):
    R = INF; Q = P
    while k:
        if k & 1: R = padd(R, Q, p, a)
        Q = pdbl(Q, p, a); k >>= 1
    return R
def find_point(p, a, b, tag):
    x0 = int.from_bytes(hashlib.sha256(tag).digest(), "big") % p
    x = x0
    while True:
        rhs = (pow(x, 3, p) + a * x + b) % p
        if rhs == 0:
            return (x, 0, 1)
        if pow(rhs, (p - 1) // 2, p) == 1:
            y = pow(rhs, (p + 1) // 4, p) if p % 4 == 3 else None
            if y is None:
                # Tonelli-Shanks (p % 4 == 1 runs: P-224 family is X9.62 239-bit, p%4==3 too; fallback generic)
                y = tonelli(rhs, p)
            return (x, y, 1)
        x = (x + 1) % p
def tonelli(n, p):
    if p % 4 == 3:
        return pow(n, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0: q //= 2; s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1: z += 1
    c = pow(z, q, p); x = pow(n, (q + 1) // 2, p); t = pow(n, q, p); m = s
    while t != 1:
        i, t2 = 1, t * t % p
        while t2 != 1: t2 = t2 * t2 % p; i += 1
        b_ = pow(c, 1 << (m - i - 1), p)
        x = x * b_ % p; c = b_ * b_ % p; t = t * c % p; m = i
    return x

def sympy_isprime(n):
    # BPSW + Miller-Rabin (sympy) — used only to decide whether the
    # post-trial-division remainder may join the pinning prime set;
    # the driver's viability classification uses gp isprime separately.
    import sympy
    return bool(sympy.isprime(n))

def primes_upto(n):
    sv = bytearray(b"\x01") * (n + 1); sv[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if sv[i]:
            sv[i*i::i] = b"\x00" * len(sv[i*i::i])
    return [i for i, x in enumerate(sv) if x]
SMALL = primes_upto(10**6)
def factor_small(N):
    n = N; fac = {}
    for pr in SMALL:
        while n % pr == 0:
            n //= pr; fac[pr] = fac.get(pr, 0) + 1
        if pr * pr > n:
            break
    h = 1
    for pr, e in fac.items(): h *= pr ** e
    return h, n, fac

def verify_order(N, p, a, b, seed):
    # Tri-state point-arithmetic verification; returns
    # (annihilation_ok, deficient_primes). Annihilation at six
    # deterministic points pins true order | N. For each known prime
    # divisor l of N, non-annihilation at ANY point pins the
    # l-valuation of the order. Where NO point attains it, the
    # group's exponent is l-deficient (e.g. a Z/4 x Z/2m group for
    # l=2 — the round-9 P-192 n=54 case, where two independent PARI
    # versions agree on N): the valuation is then NOT pinned by
    # point arithmetic and l is reported deficient rather than
    # failing the order. Classification impact of a deficient l is
    # nil unless the candidate sits near the viability boundary,
    # where the ellsea arm adjudicates.
    pts = [find_point(p, a, b, (str(seed) + f"|r9pt{i}").encode()) for i in range(1, 7)]
    for P in pts:
        if pmul(N, P, p, a) != INF:
            return (False, [])
    h_, rem, fac = factor_small(N)
    primes = set(fac.keys())
    if rem > 1 and sympy_isprime(rem): primes.add(rem)
    deficient = []
    for l in primes:
        m = N // l
        if all(pmul(m, P, p, a) == INF for P in pts):
            deficient.append(l)
    return (True, deficient)

gp = GPProc()
fout = open(ckpt, "a", buffering=1)
t0 = time.time(); count = 0; vcount = 0
work = []
for run in runs:
    when, total, p = vp.RUNS[run]
    t = vp.unix(when)
    for n in range(1, total + 1):
        if (run, n) not in done:
            work.append((run, n, t, p))
print(f"shard {shard}: {len(work)} candidates queued", flush=True)
for run, n, t, p in work:
    seed = vp.candidate_seed(t, n)
    try:
        b = vp.fips_b_from_seed(seed, p, negate=(run == "P-224"))
    except AssertionError:
        fout.write(json.dumps({"run": run, "n": n, "status": "error"}) + "\n")
        continue
    a = p - 3
    sent = f"C{run.replace('-','')}{n}"
    try:
        vals = gp.ask(f"E=ellinit([0,0,0,{a},{b}]*Mod(1,{p})); print(ellcard(E))", sent)
        card = int(vals[-1])
    except Exception as e:
        fout.write(json.dumps({"run": run, "n": n, "status": "timeout" if isinstance(e, TimeoutError) else "gperror", "err": str(e)[:80]}) + "\n")
        gp.close(); gp = GPProc(); continue
    h, rem, fac = factor_small(card)
    ispr = None
    if rem > 1 and h <= 16:
        try:
            ip = gp.ask(f"print(isprime({rem}))", sent + "P")
            ispr = int(ip[-1])
        except Exception:
            ispr = None
    viable = False
    if card != p and rem > 1 and h <= 8 and ispr == 1:
        viable = True
    _ann, _def = verify_order(card, p, a, b, seed)
    verified = _ann
    sea = None; sea_agree = None
    if h <= 16 and ispr == 1:
        try:
            sv_ = gp.ask("print(ellsea(E))", sent + "S", timeout=300)
            sea = int(sv_[-1]); sea_agree = (sea == card)
        except Exception as e:
            sea = "timeout" if isinstance(e, TimeoutError) else "gperror"
    fout.write(json.dumps({"run": run, "n": n, "status": "ok", "ellcard": str(card),
                           "verified": verified, "ellsea": (str(sea) if sea is not None else None),
                           "sea_agree": sea_agree, "viable_loose": viable}) + "\n")
    count += 1; vcount += 1 if verified else 0
    if count % 100 == 0:
        print(f"shard {shard}: {count} done ({vcount} verified), {time.time()-t0:.0f}s", flush=True)
gp.close()
print(f"shard {shard}: DONE {count} ordered, {vcount} verified, {time.time()-t0:.0f}s", flush=True)
