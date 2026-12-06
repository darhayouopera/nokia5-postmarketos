cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
echo "== before key block"; $P ta.py dis 0x2ec5e 0x72 | cut -c1-140
for f in "0x42fc0 0x60" "0x402e4 0x90" ; do echo "== $f"; $P ta.py dis $f | cut -c1-140; done
echo "== strings near spi layer"; $P ta.py xref "gf_secspi_(read|write)|spi_read_bytes|gf_.*spi|0xF0" | head
