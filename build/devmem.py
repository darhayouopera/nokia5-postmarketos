#!/usr/bin/env python3
"""32-bit MMIO peek/poke: devmem.py ADDR [VALUE]"""
import mmap, os, struct, sys
a = int(sys.argv[1], 0)
fd = os.open('/dev/mem', os.O_RDWR | os.O_SYNC)
m = mmap.mmap(fd, 4096, offset=a & ~0xfff)
v = memoryview(m).cast('I')
i = (a & 0xfff) // 4
if len(sys.argv) > 2:
    v[i] = int(sys.argv[2], 0)
print('0x%08x' % v[i])
