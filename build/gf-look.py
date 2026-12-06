import sys; sys.path.insert(0, '/root/gf')
from gf import GF
g = GF(); g.reset()
print('irq/s', g.irq_rate())
for reg, n in ((0x0000, 16), (0x0142, 4), (0x8000, 16), (0x2000, 16), (0x0842, 16), (0x0836, 10)):
    print('%04x' % reg, g.read(reg, n).hex(' '), g.read(reg, n))
for v in (0x00,):
    g.word(0x0836, v); print('after status clear: irq/s', g.irq_rate(), 'status', g.read(0x836, 10).hex(' '))
# round-trip check in firmware RAM
t = bytes(range(1, 33)); g.write(0x2000, t); b = g.read(0x2000, 32); print('ram write ok' if b == t else 'ram differs ' + b.hex(' '))
g.off()
