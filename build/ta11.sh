cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
for f in "0x33458 0xc4" "0x404b8 0x60" "0x3acd8 0xc4"; do echo "== $f"; $P ta.py dis $f | cut -c1-120; done
