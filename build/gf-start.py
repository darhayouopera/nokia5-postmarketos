#!/usr/bin/env python3
"""Load the stock firmware+config into the Goodix chip RAM and start it, following the stock updater."""
import sys, time; sys.path.insert(0, '/root/gf')
from gf import GF, H
def start(g, tries=4):
    for i in range(tries):
        g.off(); time.sleep(0.5); g.r.set_value(33, H); time.sleep(0.1)  # full power cycle
        try: return _start(g)
        except AssertionError as e: print('attempt', i + 1, e, flush=True)
    raise SystemExit('sensor did not start')
def _start(g):
    fw = open('/root/gf/fw10.bin', 'rb').read(); cfg = open('/root/gf/cfg10.bin', 'rb').read()
    g.reset(); assert g.rword(0x142) == 0x12a4, 'unexpected chip'
    g.word(0x14e, 0x200); g.word(0x14e, 0x200); time.sleep(0.01); g.word(0x146, 3)
    g.write(0x2000, fw); g.write(0x842, cfg)
    back = b''.join(g.read(0x2000 + i * 0x400, 0x400) for i in range(5))
    assert back == fw, 'firmware verify failed'
    assert g.read(0x842, len(cfg)) == cfg, 'config verify failed'
    g.word(0x842 + len(cfg), 1)
    g.word(0x146, 0); g.word(0x14e, 0); g.word(0x836, 0); time.sleep(0.005)
    seen = []
    for _ in range(20):
        v = g.rword(0x836); seen.append('%04x' % v)
        if v in (0xd000, 0xe400): break
        time.sleep(0.05)
    print('status after start:', ' '.join(seen), flush=True)
    g.word(0x836, 0); g.word(0x840, 0)
    return v in (0xd000, 0xe400)
if __name__ == '__main__':
    g = GF(); ok = start(g); print('ready' if ok else 'NOT ready')
    for i in range(6):
        time.sleep(0.5); print('irq', g.r.get_value(48), 'irq/s', g.irq_rate(), 'status', g.read(0x836, 10).hex(' '))
        g.word(0x836, 0)
    g.off()
