#!/usr/bin/env python3
"""Layout statistics of a captured frame (stays on the phone; prints aggregates only)."""
import struct, sys
sys.path.insert(0, '/root/gf')
exec(open('/root/gf/gf-img.py').read().split('wait, tag')[0].split('from gf import GF')[0])
src = open('/root/gf/gf-img.py').read()
exec(src[src.index('def crc16'):src.index('wait, tag')])
buf = open('/root/gf/fp/%s.bin' % sys.argv[1], 'rb').read()
pos, i = [], 0
while i + 260 <= len(buf):
    if buf[i + 1] == 0 and crc16(swap(buf[i + 2:i + 258])) == buf[i + 258] | buf[i + 259] << 8:
        pos.append(i); i += 260
    else:
        i += 1
print('records %d, first at %d, last at %d, gaps %s' % (len(pos), pos[0], pos[-1], sorted({b - a - 260 for a, b in zip(pos, pos[1:])})))
raw = [buf[p + 2:p + 258] for p in pos]
def mean(v): return sum(v) / len(v)
def corr(a, b):
    ma, mb = mean(a), mean(b)
    n = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    d = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
    return n / d if d else 0
for label, data in (('as read', raw), ('swapped', [swap(r) for r in raw])):
    print('==', label)
    rows = [list(struct.unpack('>128H', r)) for r in data]
    cols = list(zip(*rows))
    cm = [mean(c) for c in cols]
    print('words over 4095: %d; zero words: %d of %d' % (sum(x > 4095 for r in rows for x in r), sum(x == 0 for r in rows for x in r), 128 * len(rows)))
    print('column means:', ' '.join('%d' % m for m in cm))
    flat = [x for r in rows for x in r]
    best = sorted(((corr(flat[:-l], flat[l:]), l) for l in range(1, 200)), reverse=True)[:6]
    print('best autocorrelation lags:', ['%d:%.2f' % (l, c) for c, l in best])
    print('row means:', ' '.join('%d' % mean(r) for r in rows))
print('== records: offset id gap-before mean(big-endian of swapped)')
prev = 0
for p, r in list(zip(pos, raw))[:24]:
    print(p, '%x' % buf[p], p - prev, int(mean(struct.unpack('>128H', swap(r)))), '| gap head', buf[prev:min(p, prev + 8)].hex(' '))
    prev = p + 260
print('== all record headers (offset:id/mean)')
print(' '.join('%d:%02x%02x/%d' % (p, buf[p], buf[p + 1], mean(struct.unpack('>128H', swap(r)))) for p, r in zip(pos, raw)))
print('== candidate headers inside gaps (any second byte, valid checksum)')
j, n = 0, []
have = set(pos)
while j + 260 <= len(buf):
    if j not in have and buf[j + 1] != 0 and crc16(swap(buf[j + 2:j + 258])) == buf[j + 258] | buf[j + 259] << 8:
        n.append('%d:%02x%02x' % (j, buf[j], buf[j + 1]))
    j += 1
print(len(n), ' '.join(n[:60]))
