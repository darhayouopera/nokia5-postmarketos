cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
echo "=== key dispatch (before MENU/BACK)"; $P ta.py dis 0x30960 0x370 | cut -c1-170
echo "=== who: strings in func 2dffc"; $P - <<'P'
import ta
seen=[]
for a,s,m,o,r in ta.ins:
    if 0x2dffc<=a<0x30a00 and r is not None and ta.cstr(r) and ta.cstr(r) not in seen: seen.append(ta.cstr(r)); print('%05x %r'%(a,ta.cstr(r)))
P
