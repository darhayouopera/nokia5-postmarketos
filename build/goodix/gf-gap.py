#!/usr/bin/env python3
"""Structure of the bytes between checksummed records (a few header bytes only are printed)."""
import struct, sys
src = open('/root/gf/gf-img.py').read()
exec(src[src.index('def crc16'):src.index('wait, tag')])
buf = open('/root/gf/fp/%s.bin' % sys.argv[1], 'rb').read()
pos, i = [], 0
while i + 260 <= len(buf):
    if crc16(swap(buf[i + 2:i + 258])) == buf[i + 258] | buf[i + 259] << 8 and any(buf[i + 2:i + 258]):
        pos.append(i); i += 260
    else:
        i += 1
print('records with any header:', len(pos))
prev = 0
for p in pos:
    if p != prev:
        g = buf[prev:p]
        print('gap %5d..%5d len %3d head %s tail %s zeros %d at63 %s' % (prev, p, len(g), g[:8].hex(' '), g[-6:].hex(' '), g.count(0), [k for k, b in enumerate(g) if b in (0x63, 0x6f)][:4]))
    prev = p + 260
print('trailer from %d: len %d zeros %d head %s' % (prev, len(buf) - prev, buf[prev:].count(0), buf[prev:prev + 8].hex(' ')))
print('headers', ' '.join(buf[p:p + 2].hex() for p in pos))
rows = {p: struct.unpack('>128H', swap(buf[p + 2:p + 258])) for p in pos}
def corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    d = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / d if d else 0
sevens = [rows[p] for p in pos if buf[p] == 7]
print('row 07 vs the next one:', ' '.join('%.3f' % corr(a, b) for a, b in zip(sevens, sevens[1:])))
print('mean abs difference  :', ' '.join('%d' % (sum(abs(x - y) for x, y in zip(a, b)) / 128) for a, b in zip(sevens, sevens[1:])))
