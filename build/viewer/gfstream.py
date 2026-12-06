#!/usr/bin/env python3
"""Stream sensor frames to the PC viewer over the SSH connection (kernel SPI bus).
Nothing is written to disk on the phone. Lines on stdout: MSG text | BASE b64 | FRAME b64 | PING"""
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

import base64

def say(*a):
    print(*a, flush=True)          # raises once the viewer has gone, which ends the program

def grab(g, mode, seconds):
    """one frame in the given mode as 60 rows of 128 12-bit words, or None"""
    gfstart.start(g)
    for _ in range(2):
        g.word(0x834, 6); time.sleep(0.005)
    g.word(0x834, mode); time.sleep(0.01); g.word(0x836, 0); g.word(0x840, 0)
    end, ping = time.time() + seconds, 0
    while time.time() < end:
        s = g.read(0x836, 10)
        if s[1] == 0xC0:
            if mode:
                g.word(0x834, 0)
            g.word(0x840, 1); g.word(0x836, 2)
            buf = g.read(0x5202, 0x5e24); g.word(0x836, 0)
            rows = {}
            for _, i, d in rows_in(buf):
                if i < 60:
                    rows[(i & ~3) + 3 - (i & 3)] = d
            if len(rows) < 60:
                say('MSG неполный кадр: строк %d из 60' % len(rows)); return None
            return b''.join(rows[k] for k in range(60))
        elif s[1]:
            g.word(0x836, 0)
        if time.time() > ping:
            say('PING'); ping = time.time() + 2
        time.sleep(0.02)
    return None

# keep the loader's own messages out of the protocol
quiet = open(os.devnull, 'w')
_start = gfstart.start
def start_quietly(g):
    keep, sys.stdout = sys.stdout, quiet
    try:
        return _start(g)
    finally:
        sys.stdout = keep
gfstart.start = start_quietly

g = GFSPI(4000000)
try:
    for k in range(5, 0, -1):
        say('MSG УБЕРИТЕ ПАЛЕЦ от сканера: фон через %d' % k); time.sleep(1)
    say('MSG Не касайтесь сканера: снимаю фон...')
    base = grab(g, 0x56, 10)
    if base is None:
        say('MSG Фон не снялся'); sys.exit(1)
    say('BASE', base64.b64encode(base).decode())
    deadline = time.time() + 900
    while time.time() < deadline:
        say('MSG Приложите палец')
        f = grab(g, 0, min(60, deadline - time.time()))
        if f is not None:
            say('FRAME', base64.b64encode(f).decode())
            say('MSG Принято. Уберите палец и подождите')
            time.sleep(4)
    say('MSG Время вышло (15 минут). Закройте окно.')
finally:
    g.off()
