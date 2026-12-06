#!/usr/bin/env python3
"""Start the sensor and log every status change, plus raw key-pixel data when it moves."""
import sys, time; sys.path.insert(0, '/root/gf')
from gf import GF
import importlib.util
sp = importlib.util.spec_from_file_location('st', '/root/gf/gf-start.py'); st = importlib.util.module_from_spec(sp); sp.loader.exec_module(st)
g = GF(); ok = st.start(g); print('ready', ok, flush=True)
print('mode before', hex(g.rword(0x834)), flush=True)
MODE = int(sys.argv[1]) if len(sys.argv) > 1 else 1
g.word(0x834, MODE); time.sleep(0.1); g.word(0x836, 0)
print('mode now', hex(g.rword(0x834)), flush=True)
for reg, n in ((0xa60, 0x44), (0x9d4, 0x44), (0x99c, 14)): print('%04x %s' % (reg, g.read(reg, n).hex()), flush=True)
def u16(b): return [b[i] | b[i + 1] << 8 for i in range(0, len(b), 2)]
last = None; praw = None; t0 = time.time(); traw = 0; end = t0 + 3600
while time.time() < end:
    irq = int(g.r.get_value(48) == g.r.get_value(48).__class__.ACTIVE)
    s = g.read(0x836, 10)
    if irq or s != last:
        print('%.3f %s irq %d status %s' % (time.time() - t0, time.strftime('%H:%M:%S'), irq, s.hex(' ')), flush=True); last = s
        if irq or s[1]:
            print('   raw ', g.read(0xa60, 0x44).hex(), '\n   base', g.read(0x9d4, 0x44).hex(), '\n   pix ', g.read(0x99c, 14).hex(), flush=True)
            g.word(0x836, 0); last = None if s[1] else s
    if time.time() - traw > 0.5:
        traw = time.time(); r = u16(g.read(0xa60, 0x44))
        if praw and max(abs(a - b) for a, b in zip(r, praw)) > 25:
            print('%.3f %s raw-move %s' % (time.time() - t0, time.strftime('%H:%M:%S'), ' '.join('%x' % v for v in r)), flush=True)
        praw = r
    time.sleep(0.01)
g.off()
