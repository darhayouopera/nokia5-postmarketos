cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
F="bl #0x40c2c|; '(\[%-20s\]|FingerGoodix)|ldr r[0-9], \[pc|add r[0-9], pc ; =0x8e1048"
for a in "0x346f0 0x62" "0x3b640 0x50" "0x3beb0 0x70" "0x3e838 0x30" "0x37fe0 0x90"; do echo "== $a"; $P -B ta.py dis $a | grep -vE "$F"; done
echo "== load firmware tail: writes after cfg"; $P -B ta.py dis 0x3afbc 0x700 | grep -E "movw r1, #0x(8|9|a|1)[0-9a-f]{2}$|bl #0x40(53c|4b8|2e4|3a)" | head -60
