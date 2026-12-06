import sys; sys.path.insert(0, '/root/gf')
from gf import GF
g = GF(); g.reset()
for i in range(2):
    print('chip id %04x' % g.rword(0x142), 'word836 %04x' % g.rword(0x836))
    o = {a: g.otp(a) for a in (0x10, 0x11, 0x2d, 0x3f)}
    print('otp', {hex(k): hex(v) for k, v in o.items()}, 'ver %04x otpver %d' % (o[0x10] | o[0x11] << 8, (o[0x2d] >> 4) & 7))
g.reset()
# firmware RAM write test with the MCU held, as the stock updater does
g.word(0x14e, 0x200); g.word(0x14e, 0x200); import time; time.sleep(0.01); g.word(0x146, 3)
print('irq/s with mcu held', g.irq_rate())
t = bytes(range(1, 65)); g.write(0x2000, t); b = g.read(0x2000, 64); print('ram ok' if b == t else 'ram differs ' + b[:32].hex(' '))
g.off()
