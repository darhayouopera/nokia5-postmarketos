cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; /root/stockk/venv/bin/python - <<'P'
import ta, re
# find mode functions by referenced strings
want = {}
for a,s,m,o,r in ta.ins:
    if r is not None:
        c = ta.cstr(r)
        if c and (re.search(r'^GF_(KEY|NAV|FF|IMAGE|SLEEP|IDLE)_MODE$|gf_set_mode|gf_switch_mode|gf_mode|set_mode|SETMODE|key mode', c)): want.setdefault(ta.func(a), []).append((a,c))
for f,l in want.items(): print('func %05x' % f, [c for a,c in l][:10])
cand = [f for f,l in want.items() if any(c=='GF_KEY_MODE' for a,c in l)]
def dump(f, n=90):
    print('== %05x %s' % (f, ta.names.get(f,'')))
    i = ta.bisect.bisect_left(ta.addrs, f)
    for k in range(n):
        a,s,m,o,r = ta.ins[i+k]; e=''
        if r is not None: e=' ; '+(repr(ta.cstr(r)) if ta.cstr(r) else '')
        if m in ('bl','b.w') and o.startswith('#'): e=' ; '+ta.names.get(int(o[1:],0),'')
        print('%05x %s %s%s'%(a,m,o,e[:60]))
        if k>5 and m.startswith('push') and 'lr' in o: break
# SETMODE handler
for a,s,m,o,r in ta.ins:
    if r is not None and ta.cstr(r) and 'FP_REQUEST_SETMODE' in ta.cstr(r):
        i = ta.bisect.bisect_left(ta.addrs, a)
        print('== SETMODE case')
        for k in range(30):
            x,sz,mm,oo,rr = ta.ins[i+k]; e = ' ; '+ta.names.get(int(oo[1:],0),'') if mm in('bl','b.w') and oo.startswith('#') else ''
            print('%05x %s %s%s'%(x,mm,oo,e))
            if mm.startswith('bl') and '0x40c2c' not in oo: dump(int(oo[1:],0), 220); break
        break
P
