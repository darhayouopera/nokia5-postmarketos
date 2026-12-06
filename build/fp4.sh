cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
$P -B ta.py dis 0x424bc 0x400 | grep -vE "ldr.* r[0-9]+, \[pc|add r[0-9]+, pc ; '(FingerGoodix|gf_secspi|read_image)|bl #0x40c2c" 
echo "== rows/cols from chip config"; $P -B ta.py dis 0x3afbc 0x2c0 | grep -E "cmp|mov|str|ROW|nav_" | head -80
