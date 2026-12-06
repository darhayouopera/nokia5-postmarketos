cd /root/gx; python3 /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/ta1.py
readelf -hdS goodixfp.elf 2>&1 | head -40
readelf -s -D goodixfp.elf 2>/dev/null | head -20; readelf -r -D goodixfp.elf 2>/dev/null | head; 
which arm-linux-gnueabi-objdump arm-none-eabi-objdump llvm-objdump; /root/stockk/venv/bin/python -c "import capstone" 2>&1 | tail -1
strings -t x -n 6 goodixfp.elf | grep -E "KEY \[DOWN|GF_KEY_MODE|firmware success|sensor type|qsee_spi|chip id: |download.*fw|fw download|gf_fw|cfg download|send config|mode_switch|GF_.*_MODE" | head -60
