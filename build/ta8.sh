cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
$P ta.py dis 0x3ad9c 0x1d0 | cut -c1-160
echo "== callers of tx_load_firmware"; $P - <<'P'
import ta
for a,s,m,o,r in ta.ins:
    if m=='bl' and o=='#0x3ad9c': f=ta.func(a); print('call %05x in %05x %s'%(a,f,ta.names.get(f,'')))
P
