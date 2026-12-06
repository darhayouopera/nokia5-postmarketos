#!/usr/bin/env python3
"""Bit-banged SPI mode 0 read of Goodix registers on candidate pin groups (MOSI, MISO, CS, CLK)."""
import sys, time, glob, gpiod
from gpiod.line import Direction, Value, Bias
chip = next(p for p in sorted(glob.glob('/dev/gpiochip*')) if gpiod.Chip(p).get_info().label == '1000000.pinctrl')
H, L = Value.ACTIVE, Value.INACTIVE
def out(v): return gpiod.LineSettings(direction=Direction.OUTPUT, output_value=v)
pwr = gpiod.request_lines(chip, consumer='fp', config={33: out(H), 89: out(H)})
def reset():
    pwr.set_value(89, L); time.sleep(0.01); pwr.set_value(89, H); time.sleep(0.15)
def probe(base):
    mosi, miso, cs, clk = range(base, base + 4)
    for bias in (Bias.PULL_UP, Bias.PULL_DOWN):
        with gpiod.request_lines(chip, consumer='fp', config={mosi: out(L), cs: out(H), clk: out(L),
                miso: gpiod.LineSettings(direction=Direction.INPUT, bias=bias)}) as r:
            def xfer(tx, n=0):
                r.set_value(cs, L); got = []
                for i, b in enumerate(list(tx) + [0] * n):
                    v = 0
                    for k in range(7, -1, -1):
                        r.set_value(mosi, H if b >> k & 1 else L); r.set_value(clk, H)
                        v = v << 1 | (r.get_value(miso) == H); r.set_value(clk, L)
                    if i >= len(tx): got.append(v)
                r.set_value(cs, H); return bytes(got)
            reset()
            res = []
            for addr in (0x0000, 0x0142, 0x4220, 0x8000):
                xfer([0xF0, addr >> 8, addr & 255]); res.append('%04x=%s' % (addr, xfer([0xF1], 8).hex()))
            print(base, 'bias', bias.name, *res, flush=True)
for b in map(int, sys.argv[1:]):
    probe(b)
for line in (33, 89): pwr.set_value(line, L)
