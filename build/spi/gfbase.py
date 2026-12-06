#!/usr/bin/env python3
"""Wait for touches for a few minutes and analyse one frame per touch (kernel SPI bus).
Nothing is written to disk: frames are analysed in memory, only row numbers and statistics are printed."""
import os, struct, subprocess, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, '/tmp'); sys.path.insert(0, '/usr/lib/nokia-nd1-keys')
from gfspi import GFSPI
import gfstart

def crc16(data):
    c = 0xffff
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x8005 if c & 0x8000 else c << 1) & 0xffff
    return c

def swap(b):
    r = bytearray(b); r[0::2], r[1::2] = b[1::2], b[0::2]
    return bytes(r)

def rows_in(buf):
    out, i = [], 0
    while i + 260 <= len(buf):
        if buf[i + 1] == 0:
            d = swap(buf[i + 2:i + 258])
            if crc16(d) == buf[i + 258] | buf[i + 259] << 8:
                out.append((i, buf[i], d)); i += 260; continue
        i += 1
    return out

g = GFSPI(4000000)
try:
    for k in (1, 2):
        gfstart.start(g)
        for _ in range(2):
            g.word(0x834, 6); time.sleep(0.005)
        g.word(0x834, 0x56); time.sleep(0.01); g.word(0x836, 0); g.word(0x840, 0)
        end = time.time() + 6
        while time.time() < end:
            s = g.read(0x836, 10)
            if s[1] == 0xC0:
                g.word(0x834, 0); g.word(0x840, 1); g.word(0x836, 2)
                buf = g.read(0x5202, 0x5e24); g.word(0x836, 0)
                r = rows_in(buf)
                print('base %d: status %s, valid rows %d, distinct %d' % (k, s.hex(' '), len(r), len({i for _, i, _ in r})))
                print('  row means:', ' '.join(str(sum(struct.unpack('>128H', d)) // 128) for _, _, d in r[:16]))
                break
            time.sleep(0.02)
        else:
            print('base %d: no frame' % k)
finally:
    g.off()
