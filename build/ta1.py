import struct
d = '/root/gx/fw/'
m = open(d + 'goodixfp.mdt', 'rb').read()
phoff, = struct.unpack_from('<I', m, 28); esz, n = struct.unpack_from('<HH', m, 42)
ph = [struct.unpack_from('<8I', m, phoff + i * esz) for i in range(n)]
size = max(p[1] + p[4] for p in ph)
img = bytearray(size)
for i, p in enumerate(ph):
    t, off, va, pa, fs, ms, fl, al = p
    print(i, 'type %x off %x va %x filesz %x memsz %x flags %x' % (t, off, va, fs, ms, fl))
    try: s = open(d + 'goodixfp.b%02d' % i, 'rb').read(); img[off:off + len(s)] = s
    except FileNotFoundError: pass
open('/root/gx/goodixfp.elf', 'wb').write(img)
