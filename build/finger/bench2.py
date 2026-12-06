#!/usr/bin/env python3
"""New parser against the old one on real data, and timing of the shortened capture. No finger needed."""
import os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gfsensor as S, matcher as M
ref = np.load('/var/lib/nd1-finger/calib.npz')['base']
g = S.GFSPI(4000000)
try:
    S.load(g)
    S.set_mode(g, S.BASE_MODE)
    while g.read(0x836, 10)[1] != 0xC0:
        time.sleep(0.01)
    g.word(0x834, 0); g.word(0x840, 1); g.word(0x836, 2)
    buf = g.read(0x5202, 0x5e24); g.word(0x836, 0)
    import importlib.util
    t = time.time(); new = S.parse(buf); tn = time.time() - t
    def crc(d):
        c = 0xffff
        for x in d:
            c = ((c << 8) & 0xffff) ^ int(S._TABLE[(c >> 8) ^ x])
        return c
    i, old = 0, {}
    while i + 260 <= len(buf):
        if buf[i + 1] == 0 and buf[i] < 60 and any(buf[i + 2:i + 258]):
            d = bytearray(buf[i + 2:i + 258]); d[0::2], d[1::2] = buf[i + 3:i + 258:2], buf[i + 2:i + 258:2]
            if crc(d) == buf[i + 258] | buf[i + 259] << 8:
                old[buf[i]] = bytes(d); i += 260; continue
        i += 1
    short = S.parse(buf[:S.FIFO])
    print('parser: %d rows in %.3f s, same as the reference parser: %s, shortened read has all rows: %s' % (len(new), tn, new == old, short == new and len(short) == 60))
    for n in range(6):
        t = time.time(); f = S.grab(g, S.BASE_MODE, 5); dt = time.time() - t
        print('background capture %d: %.2f s, %s' % (n, dt, 'diff from reference %.0f' % np.abs(f.astype(float)[1:, 2:] - ref.astype(float)[1:, 2:]).mean() if f is not None else 'FAILED'))
    D = np.load('/var/lib/nd1-finger/data.npz')
    prints = np.load('/var/lib/nd1-finger/prints/right-thumb.npy')
    common = np.load('/var/lib/nd1-finger/calib.npz')['common']
    T = [M.template(M.strip(a, common)) for a in prints]
    for name in ('own', 'other'):
        full, quick, secs = [], [], []
        for x in D[name][:12]:
            t = time.time(); s = M.strip(M.prepare(D['base'], x), common); q = M.score(s, T, 0.50); secs.append(time.time() - t)
            quick.append(q >= 0.50); full.append(M.score(s, T))
        full = np.array(full)
        print('%-5s against the enrolled thumb: accepted %d/12, same decisions %s, score %.3f..%.3f, %.2f s median' % (name, sum(quick), list(full >= 0.50) == quick, full.min(), full.max(), np.median(secs)))
finally:
    g.off()
