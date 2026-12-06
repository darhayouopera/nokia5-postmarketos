cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
echo "== 424a4"; $P -B ta.py dis 0x424a4 0x60
echo "== 43528"; $P -B ta.py dis 0x43528 0x80 | grep -vE "add sp|ldr r[0-9], \[sp" 
echo "== 33d74 (read_image_with_gsc) calls"; $P -B ta.py dis 0x339fc 0x3d0 | grep -E "bl |movw|; '" | head -60
