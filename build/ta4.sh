cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
echo "== jumps to key block"; $P - <<'P'
import ta
for a,s,m,o,r in ta.ins:
    if m.startswith(('b','cb')) and ('#0x30a34' in o or '#0x30a36' in o): print('%05x %s %s'%(a,m,o))
P
echo "== GETSTATUS case"; $P ta.py dis 0x2e9bc 0x330 | grep -vE "^\S+ (str|ldr) .*sp" | cut -c1-150 | head -190
echo "== gf_get_status"; $P ta.py dis 0x34288 150 | cut -c1-150
