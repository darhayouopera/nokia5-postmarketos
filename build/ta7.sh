cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
echo "== write framing"; $P ta.py dis 0x40374 0x2c | cut -c1-120; $P ta.py dis 0x4038c 0x70 | cut -c1-120
echo "== get_status caller at 31640"; $P ta.py dis 0x316d4 0x50 | cut -c1-120
echo "== fw update"; $P ta.py dis 0x41a46 0x180 | cut -c1-150
