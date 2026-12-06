cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; /root/stockk/venv/bin/python - <<'P'
import ta
def callers(t):
    return [(a, ta.func(a)) for a,s,m,o,r in ta.ins if m in('bl','b.w') and o=='#0x%x'%t]
for t in (0x353d8, 0x32598, 0x3afbc, 0x41a00, 0x34814, 0x42cec, 0x35358):
    print('%05x %s <- %s' % (t, ta.names.get(t,''), [('%05x'%a, '%05x'%f, ta.names.get(f,'')) for a,f in callers(t)][:12]))
def dump(a,n):
    i=ta.bisect.bisect_left(ta.addrs,a)
    while ta.addrs[i]<a+n:
        x,s,m,o,r=ta.ins[i]; e=''
        if r is not None: e=' ; '+(repr(ta.cstr(r))[:70] if ta.cstr(r) else '')
        if m in('bl','b.w') and o.startswith('#'): e=' ; '+ta.names.get(int(o[1:],0),'')
        if 'FingerGoodix' not in e: print('%05x %s %s%s'%(x,m,o,e))
        i+=1
print('== cfg change'); dump(0x353d8, 0xd0)
f=ta.func(0x353d8)
print('== strings in OTP init 32598..'); 
seen=set()
for a,s,m,o,r in ta.ins:
    if 0x32598<=a<0x333e0 and r is not None and ta.cstr(r) and ta.cstr(r) not in seen: seen.add(ta.cstr(r)); print('%05x %s'%(a,ta.cstr(r)))
P
