#!/usr/bin/env python3
"""Wait for touches for a few minutes and analyse one frame per touch (kernel SPI bus).
Nothing is written to disk: frames are analysed in memory, only row numbers and statistics are printed."""
import os, struct, subprocess, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, '/tmp'); sys.path.insert(0, '/usr/lib/nokia-nd1-keys')
from gfspi import GFSPI
import gfstart

def crc16(data):
    c = 0xffff
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x8005 if c & 0x8000 else c << 1) & 0xffff
    return c

def swap(b):
    r = bytearray(b); r[0::2], r[1::2] = b[1::2], b[0::2]
    return bytes(r)

def rows_in(buf):
    out, i = [], 0
    while i + 260 <= len(buf):
        if buf[i + 1] == 0:
            d = swap(buf[i + 2:i + 258])
            if crc16(d) == buf[i + 258] | buf[i + 259] << 8:
                out.append((i, buf[i], d)); i += 260; continue
        i += 1
    return out

def notify(text):
    uid = '10000'
    env = 'XDG_RUNTIME_DIR=/run/user/%s DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/%s/bus' % (uid, uid)
    subprocess.run(['runuser', '-u', 'user', '--', 'env'] + env.split() + ['gdbus', 'call', '--session', '--timeout', '3',
        '--dest', 'org.freedesktop.Notifications', '--object-path', '/org/freedesktop/Notifications',
        '--method', 'org.freedesktop.Notifications.Notify', 'Сканер', '1', '', 'Проверка сканера', text, '[]', '{}', '4000'],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8, check=False)

MINUTES, MAX = 8, 6
g = GFSPI(4000000)
n, deadline = 0, time.time() + MINUTES * 60
try:
    while n < MAX and time.time() < deadline:
        stop = n % 2 == 0
        gfstart.start(g)
        for _ in range(2):
            g.word(0x834, 6); time.sleep(0.005)
        g.word(0x834, 0); time.sleep(0.01); g.word(0x836, 0); g.word(0x840, 0)
        notify('Приложите палец (касание %d из %d)' % (n + 1, MAX))
        print(time.strftime('%T'), 'waiting for touch', n + 1, 'variant', 'A stop-before-read' if stop else 'B keep-sampling', flush=True)
        while time.time() < deadline:
            s = g.read(0x836, 10)
            if s[1] == 0xC0:
                if stop:
                    g.word(0x840, 1)
                g.word(0x836, 2)
                t = time.time(); buf = g.read(0x5202, 0x5e24); dt = time.time() - t
                g.word(0x836, 0)
                r = rows_in(buf)
                ids = [i for _, i, _ in r]
                print(time.strftime('%T'), 'status %s, read %.2f s, valid rows %d, distinct ids %s' % (s.hex(' '), dt, len(r), ' '.join('%x' % i for i in sorted(set(ids)))))
                print('  order:', ' '.join('%x' % i for i in ids[:48]))
                print('  gaps:', ' '.join(str(r[k + 1][0] - r[k][0] - 260) for k in range(min(len(r) - 1, 48))))
                print('  row means:', ' '.join(str(sum(struct.unpack('>128H', d)) // 128) for _, _, d in r[:48]), flush=True)
                n += 1
                notify('Принято. Уберите палец')
                time.sleep(5)
                break
            elif s[1]:
                g.word(0x836, 0)
            time.sleep(0.02)
    print(time.strftime('%T'), 'done, touches', n)
    notify('Проверка окончена, кнопки возвращаются')
finally:
    g.off()
