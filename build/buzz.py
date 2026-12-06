#!/usr/bin/env python3
"""Rumble the vibrator for 0.5 s via the force-feedback interface and blink the torch."""
import fcntl, struct, os, re, time
dev = None
for blk in open('/proc/bus/input/devices').read().split('\n\n'):
    if 'spmi_haptics' in blk:
        dev = '/dev/input/' + re.search(r'event\d+', blk).group()
fd = os.open(dev, os.O_RDWR)
# struct ff_effect (48 bytes on 64-bit): type, id, direction, trigger(2xu16), replay(length,delay), pad, union (rumble: strong, weak)
eff = bytearray(48)
struct.pack_into('<HhHHHHH', eff, 0, 0x50, -1, 0, 0, 0, 500, 0)
struct.pack_into('<HH', eff, 16, 0xc000, 0xc000)
fcntl.ioctl(fd, 0x40304580, eff)   # EVIOCSFF
eid = struct.unpack_from('<h', eff, 2)[0]
os.write(fd, struct.pack('<qqHHi', 0, 0, 0x15, eid, 1))
time.sleep(0.8)
print('vibration sent, effect', eid)
os.close(fd)
l = '/sys/class/leds/white:flash/brightness'
m = int(open('/sys/class/leds/white:flash/max_brightness').read())
open(l, 'w').write(str(max(1, m // 4))); time.sleep(0.6); open(l, 'w').write('0')
print('torch blinked, max', m)
