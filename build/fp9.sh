cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; /root/stockk/venv/bin/python -B -c "
import struct
exec(open('ta.py').read().split('def cstr')[0])
p=struct.unpack('<I',rd(0x8e1128,4))[0]
print(' '.join('%x'%x for x in struct.unpack('<76I', rd(p,304))))
"
