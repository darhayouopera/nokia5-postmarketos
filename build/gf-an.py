import re, statistics as st
L = open('gf-mon.log').read().splitlines()
R = [(float(l.split()[0]), l.split()[1], [int(x, 16) for x in l.split()[3:35]]) for l in L if ' raw-move ' in l]
base = [st.median(r[2][i] for r in R if r[0] < 40) for i in range(32)]
std = [st.pstdev([r[2][i] for r in R if r[0] < 40]) for i in range(32)]
print('rows', len(R), 'span', R[0][1], R[-1][1])
prev = None
for t, clk, v in R:
    d = [(i, int(v[i] - base[i])) for i in range(32) if abs(v[i] - base[i]) > 60]
    key = tuple(i for i, _ in d)
    if d: print('%7.1f %s n=%d %s' % (t, clk, len(d), ' '.join('%d:%+d' % x for x in sorted(d, key=lambda x: -abs(x[1]))[:10])))
