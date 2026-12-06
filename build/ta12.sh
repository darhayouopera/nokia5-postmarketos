cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
$P ta.py dis 0x41bc4 0x160 | cut -c1-150
echo "== users of fw_update"; $P - <<'P'
import ta
f=ta.func(0x41a46); print('fw_update at %x'%f)
for a,s,m,o,r in ta.ins:
    if m=='bl' and o=='#0x%x'%f: g=ta.func(a); print('call %05x in %05x %s'%(a,g,ta.names.get(g,'')))
P
$P ta.py dis 0x41a00 0x50 | cut -c1-120
