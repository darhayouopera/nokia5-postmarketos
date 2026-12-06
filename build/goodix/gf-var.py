#!/usr/bin/env python3
"""Try three ways of reading an image frame while the finger is on the sensor.
Nothing is written to disk: frames are analysed in memory, only row numbers and counts are printed."""
import sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, '/usr/lib/nokia-nd1-keys')
from gf import GF
import gfstart
src = open('/tmp/gf-img.py').read()
exec(src[src.index('def crc16'):src.index('wait, tag')])
LEN = 0x5e24

def one_read(g):
    return g.read(0x5202, LEN)

def chunked(g):
    return b''.join(g.read(0x5202, min(1040, LEN - n)) for n in range(0, LEN, 1040))

def by_level(g):
    """the vendor's older path: wait for 0x5018 == 2, take as many words as 0x5204 reports"""
    out, end = b'', time.time() + 25
    while len(out) < LEN and time.time() < end:
        if g.rword(0x5018) >> 8 != 2 and g.rword(0x5018) & 255 != 2:
            time.sleep(0.002); continue
        g.word(0x5018, 0)
        n = (g.rword(0x5204) << 1) & 0xffe
        if not n:
            break
        out += g.read(0x5202, n)
    print('  level reads gave %d bytes, 5018=%04x 5204=%04x' % (len(out), g.rword(0x5018), g.rword(0x5204)))
    return out

g = GF()
try:
    for name, how in (('A: stop sampling, one read', one_read), ('B: stop sampling, pieces', chunked), ('C: stop sampling, by fill level', by_level)):
        gfstart.start(g)
        for _ in range(2):
            g.word(0x834, 6); time.sleep(0.005)
        g.word(0x834, 0); time.sleep(0.01); g.word(0x836, 0); g.word(0x840, 0)
        print(time.strftime('%T'), name, '- touch the sensor now', flush=True)
        end = time.time() + 30
        while time.time() < end:
            s = g.read(0x836, 10)
            if s[1] == 0xC0:
                g.word(0x840, 1); time.sleep(0.01); g.word(0x836, 2)
                t = time.time(); buf = how(g); g.word(0x836, 0)
                r = rows_in(buf)
                ids = [i for i, _ in r]
                print('  %.1f s, %d valid rows, distinct %s' % (time.time() - t, len(r), ' '.join('%x' % i for i in sorted(set(ids)))))
                print('  order:', ' '.join('%x' % i for i in ids[:40]), flush=True)
                break
            elif s[1]:
                g.word(0x836, 0)
            time.sleep(0.05)
        else:
            print('  no frame')
finally:
    g.off()
