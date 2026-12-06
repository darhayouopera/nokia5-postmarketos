#!/usr/bin/env python3
"""Why does the new capture lose rows? And is the enrolled thumb consistent? No finger needed."""
import os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gfsensor as S, matcher as M
import importlib.util
src = open(os.path.dirname(os.path.abspath(__file__)) + '/gfsensor.slow.py').read()
ns = {}; exec(src[src.index('def _step'):src.index('gfstart.print') if 'gfstart.print' in src else src.index('_quiet, _start')], ns)
g = S.GFSPI(4000000)
def one(stop_first, n=0x5e24):
    S.load(g)
    if stop_first:
        g.word(0x840, 1)
    for _ in range(2):
        g.word(0x834, 6); time.sleep(0.005)
    g.word(0x834, S.BASE_MODE); time.sleep(0.01); g.word(0x836, 0); g.word(0x840, 0)
    while g.read(0x836, 10)[1] != 0xC0:
        time.sleep(0.01)
    g.word(0x834, 0); g.word(0x840, 1); g.word(0x836, 2)
    buf = g.read(0x5202, n); g.word(0x836, 0)
    old = {i: (p, d) for p, i, d in ns['rows_in'](buf) if i < 60}
    new = S.parse(buf)
    missing = sorted(set(range(60)) - set(new))
    print('stop_first=%d len=%x: reference parser %d rows, new %d; missing in new: %s; last row ends at %d' % (stop_first, n, len(old), len(new), missing[:8], max(p for p, d in old.values()) + 260))
    for i in missing[:2]:
        if i in old:
            p, d = old[i]; print('   row %d at %d: nonzero bytes %d, first bytes %s' % (i, p, sum(map(bool, d)), buf[p:p + 6].hex()))
try:
    for stop in (0, 0, 1, 1):
        one(stop)
    one(0, S.FIFO); one(0)
    common = np.load('/var/lib/nd1-finger/calib.npz')['common']
    P = [M.strip(a, common) for a in np.load('/var/lib/nd1-finger/prints/right-thumb.npy')]
    T = [M.template(a) for a in P]
    loo = [M.score(a, T[:i] + T[i + 1:]) for i, a in enumerate(P)]
    print('enrolled thumb, each touch against the other 14: %s' % ' '.join('%.2f' % v for v in sorted(loo)))
finally:
    g.off()
