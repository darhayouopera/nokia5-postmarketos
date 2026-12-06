cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
for f in "0x401fc 0x68" "0x402b0 0x34" "0x403fc 0x28" "0x4053c 0x40" "0x35334 0x24"; do echo "== $f"; $P ta.py dis $f | cut -c1-130; done
echo "== get_status users and strings"; $P - <<'P'
import ta
for a,s,m,o,r in ta.ins:
    if m=='bl' and o in('#0x34288','#0x42fc0'): f=ta.func(a); print('call from %05x in %05x %s'%(a,f,ta.names.get(f,'')))
P
echo "== firmware download"; $P - <<'P'
import ta
seen=set()
for a,s,m,o,r in ta.ins:
    if 0x3ad9c<=a<0x3b000 or 0x41a00<=a<0x41bd0:
        if r is not None and ta.cstr(r) and ta.cstr(r) not in seen: seen.add(ta.cstr(r)); print('%05x %s'%(a,ta.cstr(r)))
        if m=='bl': print('%05x bl %s %s'%(a,o,ta.names.get(int(o[1:],0),'')))
P
