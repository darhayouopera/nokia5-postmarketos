#!/usr/bin/env python3
"""Timing and reliability of the final capture path, plus mode switching. No finger needed."""
import os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gfsensor as S, matcher as M
ref = np.load('/var/lib/nd1-finger/calib.npz')['base']
common = np.load('/var/lib/nd1-finger/calib.npz')['common']
g = S.GFSPI(4000000)
try:
    t = time.time(); S.load(g); print('first load %.2f s' % (time.time() - t))
    ok, secs, diff = 0, [], []
    for n in range(30):
        if n % 3 == 0:                       # switch to the keys and back, as the service does
            S.set_mode(g, 1); time.sleep(0.2); assert g.rword(0x834) == 1
        t = time.time(); f = S.grab(g, S.BASE_MODE, 5); secs.append(time.time() - t)
        if f is not None:
            ok += 1; diff.append(np.abs(f.astype(float)[1:, 2:] - ref.astype(float)[1:, 2:]).mean())
    print('captures ok %d/30, %.2f s median, difference from reference %.0f..%.0f' % (ok, np.median(secs), min(diff), max(diff)))
    got = []
    t = time.time(); f = S.grab(g, S.FINGER_MODE, 5); print('finger mode, nobody touching: %s after %.1f s' % ('no frame' if f is None else 'FRAME', time.time() - t))
    T = [M.template(M.strip(a, common)) for a in np.load('/var/lib/nd1-finger/prints/right-thumb.npy')]
    D = np.load('/var/lib/nd1-finger/data.npz')
    for name in ('own', 'other'):
        secs, v = [], []
        for x in D[name]:
            t = time.time(); v.append(M.score(M.strip(M.prepare(D['base'], x), common), T)); secs.append(time.time() - t)
        print('%-5s frames of the first session against the enrolled thumb: max %.3f, full comparison %.2f s' % (name, max(v), np.median(secs)))
finally:
    g.off()
