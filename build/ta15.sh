cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
$P ta.py dis 0x42c58 0x94 | cut -c1-90
$P - <<'P'
import ta, struct
print(ta.TEXT[0x42c58:0x42cec].hex(' '))
P
