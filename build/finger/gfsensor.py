#!/usr/bin/env python3
"""Sensor access for the fingerprint tools: one image frame as 60x128 words (kernel SPI bus)."""
import os, struct, subprocess, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/usr/lib/nokia-nd1-keys')
import numpy as np
from gfspi import GFSPI
import gfstart

def _step(c):
    for _ in range(8):
        c = ((c << 1) ^ 0x8005 if c & 0x8000 else c << 1) & 0xffff
    return c

_TABLE = np.array([_step(i << 8) for i in range(256)], np.uint16)

def parse(buf):
    """FIFO bytes -> {record id: 256 data bytes} for every record with a good checksum.
    Record: id, 0, 256 bytes (swapped in pairs), crc16. All possible starts are checked at once."""
    a = np.frombuffer(buf, np.uint8)
    n = len(a) - 259
    at = np.flatnonzero((a[1:n + 1] == 0) & (a[:n] < 60))
    sums = np.concatenate(([0], np.cumsum(a, dtype=np.int64)))
    at = at[sums[at + 260] - sums[at + 2] > 0]      # skip the gaps: zeros including the checksum (rows may be blank)
    data = a[at[:, None] + (np.arange(256) ^ 1) + 2]
    c = np.full(len(at), 0xffff, np.uint16)
    for k in range(256):
        c = (c << 8) ^ _TABLE[(c >> 8) ^ data[:, k]]
    good = c == (a[at + 258].astype(np.uint16) | a[at + 259].astype(np.uint16) << 8)
    rows, end = {}, 0
    for p, d in zip(at[good], data[good]):
        if p >= end:
            rows[int(a[p])] = d.tobytes(); end = p + 260
    return rows

gfstart.print = lambda *a, **k: None      # silence the loader only; never swap sys.stdout, other threads log

BASE_MODE, FINGER_MODE = 0x56, 0
FIFO = 0x4c40                  # the 60th distinct row ends at byte 19500; the rest of the FIFO repeats rows

def load(g):
    """firmware stays in the chip; it is loaded only at the start and after something went wrong"""
    if not getattr(g, 'loaded', False):
        gfstart.start(g); g.loaded = True

def set_mode(g, mode):
    load(g)
    g.word(0x840, 1)
    for _ in range(2):
        g.word(0x834, 6); time.sleep(0.005)
    g.word(0x834, mode); time.sleep(0.01); g.word(0x836, 0); g.word(0x840, 0)

def grab(g, mode, seconds, armed=None, cancel=None):
    """a frame as a uint16 array (60, 128), or None if none came in time"""
    set_mode(g, mode)
    if armed:
        armed()
    end = time.time() + seconds
    while time.time() < end:
        if cancel and cancel():
            return None
        s = g.read(0x836, 10)
        if s[1] == 0xC0:
            g.touched_at = time.monotonic()
            if mode:
                g.word(0x834, 0)
            g.word(0x840, 1); g.word(0x836, 2)
            buf = g.read(0x5202, FIFO); g.word(0x836, 0)
            rows = {(i & ~3) + 3 - (i & 3): d for i, d in parse(buf).items()}
            if len(rows) < 60:
                g.loaded = False
                return None
            return np.frombuffer(b''.join(rows[k] for k in range(60)), '>u2').reshape(60, 128).astype(np.uint16)
        elif s[1]:
            g.word(0x836, 0)
        time.sleep(0.01)
    g.loaded = False                    # a long silence: reload, in case the chip lost its firmware
    return None

def notify(text):
    env = ['XDG_RUNTIME_DIR=/run/user/10000', 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/10000/bus']
    subprocess.run(['runuser', '-u', 'user', '--', 'env'] + env + ['gdbus', 'call', '--session', '--timeout', '3',
        '--dest', 'org.freedesktop.Notifications', '--object-path', '/org/freedesktop/Notifications',
        '--method', 'org.freedesktop.Notifications.Notify', 'Сканер', '77', '', 'Отпечаток', text, '[]', '{}', '15000'],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8, check=False)
