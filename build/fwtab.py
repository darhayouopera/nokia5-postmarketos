import struct, sys
f = open('/root/gx/goodixfp.elf', 'rb').read()
segs = [(0, 0x3000, 0x8939e), (0x8a000, 0x8c3a0, 0x156674), (0x8e1000, 0x1e2f00, 0x210)]
def off(va):
    for v, o, n in segs:
        if v <= va < v + n: return o + va - v
def u(va): return struct.unpack_from('<I', f, off(va))[0]
cnt_p, tab_p = u(0x8e1180), u(0x8e109c)
cnt, tab = u(cnt_p), u(tab_p) if False else tab_p
print('count ptr %x -> %d, table %x' % (cnt_p, cnt, tab))
def s(o, n=64): return f[o:o + n].split(b'\0')[0].decode('latin1')
for i in range(cnt):
    o = off(tab) + i * 0x15b4
    head = struct.unpack_from('<5I', f, o); flags = struct.unpack_from('<8I', f, o + 0x94)
    fw = f[o + 0xb4:o + 0x14b4]; cfg = f[o + 0x14b4:o + 0x15b4]
    print(i, ['%x' % x for x in head], '|', s(o + 0x14), '|', s(o + 0x54), '| flags', list(flags), '| fw', fw[:12].hex(), 'used', len(fw.rstrip(b'\0')), '| cfg', cfg[:12].hex())
    open('/root/gx/fw%d.bin' % i, 'wb').write(fw); open('/root/gx/cfg%d.bin' % i, 'wb').write(cfg)
