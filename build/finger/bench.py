#!/usr/bin/env python3
"""Can the sensor be re-armed without reloading its firmware? Timing and sanity checks, no finger needed."""
import os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from gfsensor import *

ref = np.load('/var/lib/nd1-finger/calib.npz')['base'].astype(float)[1:, 2:]
g = GFSPI(4000000)

def arm(mode):
    for _ in range(2):
        g.word(0x834, 6); time.sleep(0.005)
    g.word(0x834, mode); time.sleep(0.01); g.word(0x836, 0); g.word(0x840, 0)

def collect(mode, seconds):
    end = time.time() + seconds
    while time.time() < end:
        s = g.read(0x836, 10)
        if s[1] == 0xC0:
            t0 = time.time()
            if mode:
                g.word(0x834, 0)
            g.word(0x840, 1); g.word(0x836, 2)
            buf = g.read(0x5202, 0x5e24); g.word(0x836, 0)
            t1 = time.time()
            rows, last = {}, 0
            for pos, i, d in rows_in(buf):
                if i < 60:
                    r = (i & ~3) + 3 - (i & 3)
                    if r not in rows:
                        last = max(last, pos)
                    rows[r] = d
            t2 = time.time()
            if len(rows) < 60:
                return 'rows %d' % len(rows)
            f = np.frombuffer(b''.join(rows[k] for k in range(60)), '>u2').reshape(60, 128)
            return 'ok read %.2f parse %.2f lastrow@%d diff %.0f' % (t1 - t0, t2 - t1, last, np.abs(f[1:, 2:] - ref).mean())
        elif s[1]:
            g.word(0x836, 0)
        time.sleep(0.02)
    return 'no frame'

try:
    t = time.time(); gfstart.start(g); print('firmware load with power cycle: %.2f s' % (time.time() - t))
    for n in range(2):
        t = time.time(); arm(BASE_MODE); r = collect(BASE_MODE, 5); print('first/after load, background %d: %.2f s %s' % (n, time.time() - t, r))
    for n in range(4):
        t = time.time(); arm(BASE_MODE); r = collect(BASE_MODE, 5); print('re-arm background %d: %.2f s %s' % (n, time.time() - t, r))
    t = time.time(); arm(FINGER_MODE); print('re-arm finger mode, nobody touching, 6 s: %s' % collect(FINGER_MODE, 6))
    arm(BASE_MODE); print('background after waiting in finger mode:', collect(BASE_MODE, 5))
    g.word(0x840, 1); g.word(0x834, 6); time.sleep(0.005); g.word(0x834, 1); time.sleep(0.1); g.word(0x836, 0); g.word(0x840, 0); time.sleep(0.3)
    print('back to key mode without reload: mode %d status %s' % (g.rword(0x834), g.read(0x836, 10).hex()))
    arm(BASE_MODE); print('image again after key mode:', collect(BASE_MODE, 5))
finally:
    g.off()
