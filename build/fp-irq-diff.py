"""Report every deviation from the idle rhythm (0.3 ms pulse every 21 ms)."""
L = [(float(a), b) for a, b, *_ in (l.split() for l in open('/tmp/fp-irq.log') if l[:1].isdigit())]
r = [t for t, e in L if e == 'rising']
up = float(open('/proc/uptime').read().split()[0])
print('pulses', len(r), 'span %.1f..%.1f s' % (r[0], r[-1]), 'uptime', up)
odd = [(a, (b - a) * 1000) for a, b in zip(r, r[1:]) if not 19.5 < (b - a) * 1000 < 22.5]
print('odd periods', len(odd)); [print('  at %.2f  %.1f ms' % x) for x in odd[:60]]
w = [(t, (L[i+1][0] - t) * 1000) for i, (t, e) in enumerate(L[:-1]) if e == 'rising']
ow = [x for x in w if not 0.2 < x[1] < 0.45]
print('odd widths', len(ow)); [print('  at %.2f  %.3f ms' % x) for x in ow[:60]]
