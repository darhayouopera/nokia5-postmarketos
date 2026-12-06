"""Find sensor register tables (records of u16 address, u16 value, u32 delay) in a stock camera library."""
import re, struct, sys
d = open(sys.argv[1], 'rb').read()
def rec(o):
    return struct.unpack_from('<HHI', d, o)
runs, o = [], 0
while o + 8 <= len(d):
    n, p = 0, o
    while p + 8 <= len(d):
        a, v, w = rec(p)
        if w > 200 or not (0x0100 <= a <= 0xFCFC):
            break
        n, p = n + 1, p + 8
    if n >= 8:
        keys = {rec(o + i * 8)[0] for i in range(n)}
        if len(keys) >= 4:
            runs.append((o, n))
        o = p
    else:
        o += 4
if len(sys.argv) < 3:
    for o, n in runs:
        t = dict((a, v) for a, v, w in (rec(o + i * 8) for i in range(n)))
        show = ' '.join('%s=%s' % (k, t[r]) for k, r in (('x', 0x34C), ('y', 0x34E), ('line', 0x342), ('frame', 0x340)) if r in t)
        print('0x%06x %5d records, first %s | %s' % (o, n, ' '.join('%04x:%04x' % rec(o + i * 8)[:2] for i in range(3)), show))
    for m in re.finditer(rb's5k3l8[a-z0-9_]*\x00', d):
        w = struct.unpack_from('<24I', d, m.start() + 32)
        if any((x >> 16) == 0x30C8 or x == 0x30C8 for x in w):
            print('sensor description at 0x%x %s' % (m.start(), ' '.join('%08x' % x for x in w[:12])))
else:
    for o in (int(x, 16) for x in sys.argv[2:]):
        n = dict(runs)[o]
        print('--- 0x%x (%d)' % (o, n))
        print(' '.join('%04x:%04x%s' % (a, v, '+%d' % w if w else '') for a, v, w in (rec(o + i * 8) for i in range(n))))
