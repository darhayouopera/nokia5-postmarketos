#!/usr/bin/env python3
"""Group gpiomon edges into bursts: start, length, edge count, pulse widths."""
L = [(float(a), b) for a, b, *_ in (l.split() for l in open('/tmp/fp-irq.log') if l[:1].isdigit())]
print('edges', len(L))
g = []
for t, e in L:
    if not g or t - g[-1][-1][0] > 0.5: g.append([])
    g[-1].append((t, e))
up = float(open('/proc/uptime').read().split()[0])
print('bursts', len(g), 'seconds since last edge: %.1f' % (up - L[-1][0]) if L else '')
for b in g[-15:]:
    hi = [b[i + 1][0] - t for i, (t, e) in enumerate(b[:-1]) if e == 'rising']
    print('%.2f dur %.3f s edges %d high-ms %s' % (b[0][0], b[-1][0] - b[0][0], len(b), [round(x * 1000, 2) for x in hi[:6]]))
