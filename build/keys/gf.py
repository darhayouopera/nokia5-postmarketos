#!/usr/bin/env python3
"""Userspace Goodix access over bit-banged SPI (gpio85-88). Framing taken from the stock trusted module."""
import time, glob, gpiod
from gpiod.line import Direction, Value, Edge
H, L = Value.ACTIVE, Value.INACTIVE
class GF:
    def __init__(self):
        chip = next(p for p in sorted(glob.glob('/dev/gpiochip*')) if gpiod.Chip(p).get_info().label == '1000000.pinctrl')
        out = lambda v: gpiod.LineSettings(direction=Direction.OUTPUT, output_value=v)
        inp = gpiod.LineSettings(direction=Direction.INPUT)
        self.r = gpiod.request_lines(chip, consumer='gf', config={33: out(H), 89: out(H), 85: out(L), 87: out(H), 88: out(L), 86: inp,
            48: gpiod.LineSettings(direction=Direction.INPUT, edge_detection=Edge.RISING)})
    def reset(self):
        self.r.set_value(89, L); time.sleep(0.01); self.r.set_value(89, H); time.sleep(0.1)
    def xfer(self, tx, n=0):
        s = self.r.set_value; got = []; s(87, L)
        for i, b in enumerate(list(tx) + [0] * n):
            v = 0
            for k in range(7, -1, -1):
                s(85, H if b >> k & 1 else L); v = v << 1 | (self.r.get_value(86) == H); s(88, H); s(88, L)
            if i >= len(tx): got.append(v)
        s(87, H); return bytes(got)
    @staticmethod
    def swap(b):
        b = bytearray(b)
        for i in range(0, len(b) - 1, 2): b[i], b[i + 1] = b[i + 1], b[i]
        return bytes(b)
    def read(self, reg, n):
        m = n + (n & 1); self.xfer([0xF0, reg >> 8, reg & 255]); return self.swap(self.xfer([0xF1], m))[:n]
    def write(self, reg, data):
        d = bytes(data) + (b'\0' if len(data) & 1 else b''); w = len(d) // 2
        self.xfer(bytes([0xF0, reg >> 8, reg & 255, w >> 8, w & 255]) + self.swap(d))
    def word(self, reg, v):
        self.xfer([0xF0, reg >> 8, reg & 255, 0, 1, v >> 8, v & 255, 0])
    def rword(self, reg):
        """stock read_word: raw big-endian bytes"""
        self.xfer([0xF0, reg >> 8, reg & 255]); b = self.xfer([0xF1], 4); return b[0] << 8 | b[1]
    def otp(self, a):
        self.word(0x4300, 0)
        if a <= 0x1f:
            v = self.rword(0x4302); self.word(0x4302, (v & 255) | a << 8)
            self.word(0x4300, 2); self.word(0x4300, 0)
            return self.rword(0x4304) & 255
        v = self.rword(0x4308); self.word(0x4308, (v & 255) | ((0xE000 + (a << 8)) & 0xFFFF))
        self.word(0x4300, 0x200); self.word(0x4300, 0)
        return self.rword(0x4304) >> 8
    def irq_rate(self, t=0.5):
        n = 0; last = self.r.get_value(48); end = time.time() + t
        while time.time() < end:
            v = self.r.get_value(48)
            if v != last: n += v == H; last = v
        return n / t
    def off(self):
        self.r.set_value(89, L); self.r.set_value(33, L)
