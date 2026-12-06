#!/usr/bin/env python3
"""Try to read one frame from the Goodix sensor (image mode). Run as root with nokia-nd1-keys stopped.
A fingerprint is biometric data: the frame stays on the phone (/root/gf/fp, root only); only counts and
statistics are printed.   usage: gf-img.py <seconds to wait> [tag] [mode: 0 finger image, 0x56 base without finger]"""
import os, struct, sys, time
sys.path.insert(0, '/usr/lib/nokia-nd1-keys')
from gf import GF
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
    """records of 260 bytes: id, 0, 256 data bytes, crc16 of the pairwise swapped data"""
    out, i = [], 0
    while i + 260 <= len(buf):
        if buf[i + 1] == 0:
            d = swap(buf[i + 2:i + 258]); want = buf[i + 258] | buf[i + 259] << 8
            if crc16(d) == want:
                out.append((buf[i], d)); i += 260; continue
        i += 1
    return out

wait, tag = float(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else 'frame'
mode = int(sys.argv[3], 0) if len(sys.argv) > 3 else 0
g = GF()
try:
    gfstart.start(g)
    for _ in range(2):                       # the vendor passes through idle before switching
        g.word(0x834, 6); time.sleep(0.005)
    g.word(0x834, mode); time.sleep(0.01); g.word(0x836, 0); g.word(0x840, 0)
    print('mode register 834 =', hex(g.rword(0x834)), flush=True)
    end, last, got = time.time() + wait, None, False
    while time.time() < end and not got:
        s = g.read(0x836, 10)
        if s.hex() != last:
            last = s.hex(); print(time.strftime('%T'), 'status', s.hex(' '), flush=True)
        if s[1] == 0xC0:
            if mode:
                g.word(0x834, 0); g.word(0x840, 1)
            g.word(0x836, 2); t = time.time()
            buf = g.read(0x5202, 0x5e24)
            g.word(0x836, 0)
            print('read %d bytes in %.1f s' % (len(buf), time.time() - t))
            os.makedirs('/root/gf/fp', mode=0o700, exist_ok=True)
            fd = os.open('/root/gf/fp/%s.bin' % tag, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            os.write(fd, buf); os.close(fd)
            r = rows_in(buf)
            print('rows with a valid checksum: %d, ids: %s' % (len(r), ' '.join('%x' % i for i, _ in r)))
            print('zero bytes %d, ff bytes %d' % (buf.count(0), buf.count(255)))
            for name, fmt in (('big', '>128H'), ('little', '<128H')):
                v = [x for i, d in r if i < 0x60 for x in struct.unpack(fmt, d)]
                if v:
                    m = sum(v) / len(v)
                    print('%s-endian: min %d max %d mean %.0f spread %.0f' % (name, min(v), max(v), m, (sum((x - m) ** 2 for x in v) / len(v)) ** .5))
            got = True
        elif s[1]:
            g.word(0x836, 0)
        time.sleep(0.05)
    if not got:
        print('no frame')
    g.word(0x840, 1)
finally:
    g.off()
