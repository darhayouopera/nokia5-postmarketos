cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
$P -B ta.py dis 0x3ad9c 0xf0
echo "== table entry 10 header"; od -A x -t x4 -N 0xb4 /root/gx/fw10.bin 2>/dev/null | head -3; ls /root/gx/*.bin | head; grep -n "+0xb4\|0xb4\|flag\|write" fwtab.py | head -20
