#!/usr/bin/env python3
"""Scores in the real configuration (matcher.py, 16 templates). Prints numbers only."""
import time, sys
import numpy as np
sys.path.insert(0, '/root/finger-dev')
from matcher import *
D = np.load('/var/lib/nd1-finger/data.npz')
base = D['base']
own = [prepare(base, f) for f in D['own']]; other = [prepare(base, f) for f in D['other']]
rng = np.random.default_rng(7)
cm = common_pattern(other)
O = [strip(a, cm) for a in own]; T = [template(a) for a in O]
genuine = []
t0 = time.time()
for i in range(20):
    pick = rng.choice([k for k in range(20) if k != i], 16, replace=False)
    genuine.append(score(O[i], [T[k] for k in pick]))
dt = (time.time() - t0) / 20
impostor = []
for j in range(20):                      # the common pattern never includes the frame under test
    c = common_pattern(other[:j] + other[j + 1:])
    pick = rng.choice(20, 16, replace=False)
    impostor.append(score(strip(other[j], c), [template(strip(own[k], c)) for k in pick]))
g, i = np.sort(genuine), np.sort(impostor)
print('own   :', ' '.join('%.3f' % v for v in g))
print('other :', ' '.join('%.3f' % v for v in i))
for th in (0.44, 0.46, 0.48, 0.50, 0.52):
    print('threshold %.2f: own accepted %d/20, other accepted %d/20' % (th, (g > th).sum(), (i > th).sum()))
print('seconds per comparison %.2f' % dt)
# is a background frame with a finger on the sensor recognisable?
b = base.astype(float)[1:, 2:]
dev = lambda f: float(np.abs(f.astype(float)[1:, 2:] - b).mean())
for name in ('own', 'other'):
    v = [dev(f) for f in D[name]]
    print('mean |frame - background| %s: %.0f..%.0f' % (name, min(v), max(v)))
print('background level %.0f' % b.mean())
