import sys, time, fcntl, struct, os
sys.dont_write_bytecode = True
sys.path.insert(0, '/tmp'); sys.path.insert(0, '/usr/lib/nokia-nd1-keys')
from gfspi import GFSPI, SPI_IOC_WR_MODE, H
class Shift(GFSPI):
    """mode 0, but MISO is one bit late: rebuild each byte from the previous one's last bit"""
    def xfer(self, tx, n=0):
        total = len(tx) + n
        import array
        t = array.array('B', bytes(tx) + bytes(n)); r = array.array('B', bytes(total))
        msg = struct.pack('QQIIHBBBBBB', t.buffer_info()[0], r.buffer_info()[0], total, self.speed, 0, 8, 0, 0, 0, 0, 0)
        fcntl.ioctl(self.fd, 0x40206B00, msg)
        r = r.tobytes()
        return bytes(((r[i - 1] & 1) << 7 | r[i] >> 1) & 255 for i in range(len(tx), total))
for name, cls, mode in (('mode2', GFSPI, 2), ('mode0+shift', Shift, 0)):
    for speed in (500000, 4000000):
        g = cls(speed)
        fcntl.ioctl(g.fd, SPI_IOC_WR_MODE, struct.pack('B', mode))
        g.off(); time.sleep(0.5); g.r.set_value(33, H); time.sleep(0.1); g.reset()
        ids = ['%04x' % g.rword(0x142) for _ in range(5)]
        g.word(0x14e, 0x200); g.word(0x14e, 0x200); time.sleep(0.01); g.word(0x146, 3)
        pat = bytes((i * 37 + i // 7) & 255 for i in range(1024))
        g.write(0x2000, pat); t = time.time(); back = g.read(0x2000, 1024); dt = time.time() - t
        bad = [i for i in range(1024) if back[i] != pat[i]]
        print(name, speed, 'ids', ' '.join(ids), '| ram errors %d first %s sent %s got %s | 1 KiB read %.3f s' % (len(bad), bad[:3], pat[:6].hex(), back[:6].hex(), dt), flush=True)
        g.off(); g.r.release(); os.close(g.fd)
