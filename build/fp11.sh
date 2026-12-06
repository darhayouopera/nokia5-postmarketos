cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
F="bl #0x40c2c|; '(\[%-20s\]|FingerGoodix)"
echo "== set_mode 42cec"; $P -B ta.py dis 0x42cec 0x110 | grep -vE "$F"
echo "== SETMODE request"; $P -B ta.py dis 0x2e2e0 0x70 | grep -vE "$F"
echo "== init_capture 33acc"; $P -B ta.py dis 0x33b8e 0xa0 | grep -E "bl |movw"
echo "== capture 33d74"; $P -B ta.py dis 0x33d74 0x580 | grep -E "bl |movw|; '" | grep -vE "$F"
echo "== tbb bytes"; $P -B -c "
exec(open('ta.py').read().split('def scan')[0]); print(rd(0x42c6a,0x16).hex(' '))"
