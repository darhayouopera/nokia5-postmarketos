import re,collections
L=[l for l in open('nav-test2.txt',encoding='utf-8',errors='replace') if ' raw ' in l and '|' in l]
R=[]
for l in L:
    t=l.split()[2]; a,b=l.split(' raw ')[1].split('|')
    a=[int(x,16) for x in a.split()]; b=[int(x,16) for x in b.split()]
    R.append((t,a,b))
print(len(R))
if R:
    print('first',R[0][0],'last',R[-1][0])
    for i in range(len(R[0][2])):
        v=collections.Counter(r[2][i] for r in R)
        if len(v)>1: print('buf',60+i,v.most_common(8))
    # touch sessions
    prev=None; grp=[]
    def sec(t): h,m,s=t.split(':'); return int(h)*3600+int(m)*60+float(s)
    for r in R:
        if prev is None or sec(r[0])-sec(prev)>0.25: grp.append([])
        grp[-1].append(r); prev=r[0]
    for g in grp[-60:]:
        def pts(a):
            out=[]
            for k in (0,6):
                p=a[k:k+6]
                if len(p)==6 and p[0]!=0xff: out.append((p[0]>>3,p[0]&7,(p[1]<<4)|(p[3]>>4),(p[2]<<4)|(p[3]&15)))
            return out
        print(g[0][0],len(g),pts(g[0][1]),pts(g[len(g)//2][1]),' '.join('%02x'%x for x in g[len(g)//2][1]))
