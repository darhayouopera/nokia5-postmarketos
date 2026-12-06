#!/usr/bin/env python3
"""Goodix access over the hardware SPI bus (spidev). Run with nokia-nd1-keys stopped and nd1_spi7ov loaded.
usage: gfspi.py [speed_hz]   - reads the chip id, then loads the firmware and checks it"""
import array, fcntl, glob, os, struct, sys, time, gpiod
from gpiod.line import Direction, Value, Edge
sys.dont_write_bytecode = True
sys.path.insert(0, '/usr/lib/nokia-nd1-keys')
from gf import GF, H, L
import gfstart

SPI_IOC_MESSAGE_1 = 0x40206B00
SPI_IOC_WR_MODE = 0x40016B01

class GFSPI(GF):
    def __init__(self, speed=1000000, dev=None):
        chip = next(p for p in sorted(glob.glob('/dev/gpiochip*')) if gpiod.Chip(p).get_info().label == '1000000.pinctrl')
        out = gpiod.LineSettings(direction=Direction.OUTPUT, output_value=H)
        self.r = gpiod.request_lines(chip, consumer='gfspi', config={33: out, 89: out,
            48: gpiod.LineSettings(direction=Direction.INPUT, edge_detection=Edge.RISING)})
        self.speed = speed
        self.fd = os.open(dev or sorted(glob.glob('/dev/spidev*'))[0], os.O_RDWR)
        fcntl.ioctl(self.fd, SPI_IOC_WR_MODE, struct.pack('B', 0))

    def xfer(self, tx, n=0):
        total = len(tx) + n
        t = array.array('B', bytes(tx) + bytes(n)); r = array.array('B', bytes(total))
        msg = struct.pack('QQIIHBBBBBB', t.buffer_info()[0], r.buffer_info()[0], total, self.speed, 0, 8, 0, 0, 0, 0, 0)
        fcntl.ioctl(self.fd, SPI_IOC_MESSAGE_1, msg)
        # the chip shifts MISO on the rising edge, so what mode 0 samples is one bit late:
        # rebuild each byte from the last bit of the one before it
        r = r.tobytes()
        return bytes(((r[i - 1] & 1) << 7 | r[i] >> 1) & 255 for i in range(len(tx), total))

if __name__ == '__main__':
    g = GFSPI(int(sys.argv[1]) if len(sys.argv) > 1 else 1000000)
    try:
        g.off(); time.sleep(0.5); g.r.set_value(33, H); time.sleep(0.1); g.reset()
        print('chip id: %04x (expected 12a4)' % g.rword(0x142), flush=True)
        t = time.time(); ok = gfstart.start(g)
        print('firmware load %s in %.2f s' % ('ok' if ok else 'finished without ready status', time.time() - t))
    finally:
        g.off()
