import collections
L = [(float(a), b) for a, b, *_ in (l.split() for l in open('/tmp/fp-irq.log') if l[:1].isdigit())]
r = [t for t, e in L if e == 'rising']
d = collections.Counter(round((b - a) * 1000) for a, b in zip(r, r[1:]))
h = collections.Counter(round((L[i+1][0] - t) * 1000, 1) for i, (t, e) in enumerate(L[:-1]) if e == 'rising')
print('pulses', len(r), 'period ms', d.most_common(8), 'high ms', h.most_common(6))
