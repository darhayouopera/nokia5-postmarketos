#!/usr/bin/env python3
"""Short buzzes on the PMIC vibrator (force feedback rumble)."""
import fcntl, glob, os, struct, time
EVIOCSFF = 0x40304580
EV_FF, FF_RUMBLE = 0x15, 0x50

def device():
    for d in glob.glob('/sys/class/input/event*'):
        if open(d + '/device/name').read().strip() == 'spmi_haptics':
            return '/dev/input/' + os.path.basename(d)
    raise OSError('no vibrator')

def buzz(*ms, strength=0xffff, gap=0.09):
    """buzz(60) is one short tick, buzz(120, 120) two longer ones"""
    fd = os.open(device(), os.O_RDWR)
    try:
        for n, length in enumerate(ms):
            if n:
                time.sleep(gap)
            e = bytearray(48)
            struct.pack_into('HhHHHHH', e, 0, FF_RUMBLE, -1, 0, 0, 0, length, 0)
            struct.pack_into('HH', e, 16, strength, strength)
            fcntl.ioctl(fd, EVIOCSFF, e, True)
            eid = struct.unpack_from('h', e, 2)[0]
            os.write(fd, struct.pack('llHHi', 0, 0, EV_FF, eid, 1))
            time.sleep(length / 1000 + 0.02)
    finally:
        os.close(fd)

if __name__ == '__main__':
    buzz(150, 150, 150)
    print('buzzed')
