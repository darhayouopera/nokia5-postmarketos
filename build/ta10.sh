cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
$P ta.py dis 0x3afbc 0xe4 | cut -c1-150
$P - <<'P'
import ta
for f in sorted({int(o[1:],0) for a,s,m,o,r in ta.ins if 0x3afbc<=a<0x3b0a0 and m=='bl' and o.startswith('#')}):
    if f not in (0x40c2c,0x40a10,0x40a3c,0x40a68):
        print('== callee %x %s'%(f,ta.names.get(f,'')))
        i=ta.bisect.bisect_left(ta.addrs,f); n=0
        while n<55:
            a,s,m,o,r=ta.ins[i]; e=''
            if r is not None: e=' ; '+(repr(ta.cstr(r)) if ta.cstr(r) else '')
            if m in('bl','b.w') and o.startswith('#'): e=' ; '+ta.names.get(int(o[1:],0),'')
            print('%05x %s %s%s'%(a,m,o,e[:100])); i+=1; n+=1
            if (m=='pop' and 'pc' in o) or (m=='pop.w' and 'pc' in o) or m=='b.w' : break
P
