L = open('gf-mon.log').read().splitlines()
R = [(l.split()[1], [int(x, 16) for x in l.split()[3:37]]) for l in L if ' raw-move ' in l]
b = R[0][1]
for clk, v in R[-90:]:
    print(clk, 'k32 %5d k33 %5d' % (v[32] - b[32], v[33] - b[33]), 'main-max %d' % max(abs(v[i] - b[i]) for i in range(32)))
