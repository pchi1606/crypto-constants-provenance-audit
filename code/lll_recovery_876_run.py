#!/usr/bin/env python3
"""Reproducible run: independent lattice recovery for candidate 876's seed.
Imports the validated recovery from lll_recovery2.py (defs only), recovers the
stream state from candidate 876's seed bytes (as archived in the manuscript's
record), walks back 20*875+1 = 17,501 LCG steps, and checks the initial state
against the srand48 form and against the published-seed run's initial state."""
import importlib.util, json
src = open('expansion/lll_recovery2.py').read()
g = {}
exec(src.split('res = {}')[0], g)
seed876 = "50C71A63F911DB7B2F31618ECF609D37154437F9"
y = [int(seed876[i:i+2], 16) for i in range(0, 40, 2)]
s0 = g['recover'](y)
out = {"seed876_recovered": s0 is not None}
if s0 is not None:
    x0 = g['walk_back'](s0, 20 * 875 + 1)
    out.update({"walkback_initial_state": hex(x0),
                "same_initial_state_as_1842_run": x0 == 0x33F507E2330E,
                "t": x0 >> 16, "low16_is_0x330E": (x0 & 0xFFFF) == 0x330E})
print(json.dumps(out, indent=1))
json.dump(out, open('expansion/lll_recovery_876.json', 'w'), indent=1)
