cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
F="bl #0x40c2c|; '(\[%-20s\]|FingerGoodix)"
echo "== flags"; $P -B ta.py dis 0x3ad9c 0x180 | grep -vE "$F" | grep -E "154|ldrb|ubfx|and|lsr|str|cmp|tst" | head -40
echo "== 43a9c"; $P -B ta.py dis 0x43a9c 0x60
echo "== 42454"; $P -B ta.py dis 0x42454 0x50
echo "== row tables"; $P -B -c "
import sys; sys.argv=['x','xref','zzzz']; exec(open('ta.py').read().split('if __name__')[0])
import struct
for v in (0x8e1128,0x8e11dc,0x8e120c,0x8e11a8):
    p=struct.unpack('<I',rd(v,4))[0]; print(hex(v),'->',hex(p), rd(p,64).hex(' '))
"
