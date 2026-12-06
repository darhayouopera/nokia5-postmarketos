cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
$P -B ta.py dis 0x43588 0x2f0 | grep -vE "bl #0x40c2c|; '(\[%-20s\]|FingerGoodix)" 
echo "== 42690"; $P -B ta.py dis 0x42690 0x30 | cut -c1-100
