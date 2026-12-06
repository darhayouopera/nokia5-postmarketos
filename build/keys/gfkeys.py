#!/usr/bin/env python3
"""Nokia 5 (nd1) navigation keys.

All three keys are reported by the Goodix fingerprint sensor. This service loads the sensor
firmware, puts it into key mode and turns its events into keyboard input:
  left key   -> short press: Alt+Left (back); long press: Alt+F4 (close the window)
  middle key -> Super+A (Phosh app grid, "home")
  right key  -> Super+S (Phosh overview of running apps)
"""
import fcntl, os, struct, sys, time
sys.path.insert(0, '/usr/lib/nokia-nd1-keys')
from gf import GF
import gfstart

EV_SYN, EV_KEY = 0, 1
KEY_A, KEY_S, KEY_LEFTALT, KEY_F4, KEY_LEFT, KEY_LEFTMETA = 30, 31, 56, 62, 105, 125
BACK, CLOSE = (KEY_LEFTALT, KEY_LEFT), (KEY_LEFTALT, KEY_F4)
HOME_GRID, OVERVIEW = (KEY_LEFTMETA, KEY_A), (KEY_LEFTMETA, KEY_S)
LONG_PRESS = 0.8
# the sensor chatters (release/press every 0.16-0.2 s) under a resting finger: a release only
# counts if the key stays up this long
RELEASE_DELAY = 0.25
STUCK = 10
UI_SET_EVBIT, UI_SET_KEYBIT, UI_DEV_SETUP, UI_DEV_CREATE = 0x40045564, 0x40045565, 0x405C5503, 0x5501
REG_STATUS, REG_MODE, KEY_MODE = 0x836, 0x834, 1
# status byte 5: (valid bit, down bit); the firmware calls the left key "menu" and the right one "back"
LEFT, MIDDLE, RIGHT = (0x08, 0x04), (0x02, 0x01), (0x20, 0x10)
NAMES = {LEFT: 'left', MIDDLE: 'middle', RIGHT: 'right'}

class Keyboard:
    def __init__(self):
        self.fd = os.open('/dev/uinput', os.O_WRONLY)
        fcntl.ioctl(self.fd, UI_SET_EVBIT, EV_KEY)
        for k in BACK + CLOSE + HOME_GRID + OVERVIEW:
            fcntl.ioctl(self.fd, UI_SET_KEYBIT, k)
        fcntl.ioctl(self.fd, UI_DEV_SETUP, struct.pack('HHHH80sI', 0x19, 0x27c6, 0x0318, 1, b'nd1-navkeys', 0))
        fcntl.ioctl(self.fd, UI_DEV_CREATE)

    def tap(self, combo):
        for code in combo:
            self.key(code, True)
        for code in reversed(combo):
            self.key(code, False)

    def key(self, code, down):
        for t, c, v in ((EV_KEY, code, int(down)), (EV_SYN, 0, 0)):
            os.write(self.fd, struct.pack('llHHi', 0, 0, t, c, v))

class Buttons:
    """Debounces raw key reports and sends the key combinations."""
    def __init__(self, kb):
        self.kb = kb
        self.since = {}      # held keys: time of press
        self.up_at = {}      # released keys waiting out RELEASE_DELAY: time it becomes final
        self.long_done = False

    def raw(self, k, down, now):
        if down:
            self.up_at.pop(k, None)
            if k in self.since:
                return
            self.since[k] = now
            self.log(k, 'down')
            if k == LEFT:
                self.long_done = False
            else:                    # app grid and overview toggle once per press
                self.kb.tap(HOME_GRID if k == MIDDLE else OVERVIEW)
        elif k in self.since and k not in self.up_at:
            self.up_at[k] = now + RELEASE_DELAY

    def release(self, k):
        self.up_at.pop(k, None)
        del self.since[k]
        self.log(k, 'up')
        if k == LEFT and not self.long_done:
            self.kb.tap(BACK)

    def tick(self, now):
        for k, due in list(self.up_at.items()):
            if now >= due:
                self.release(k)
        if LEFT in self.since and LEFT not in self.up_at and not self.long_done                 and now - self.since[LEFT] >= LONG_PRESS:
            self.long_done = True
            self.kb.tap(CLOSE)
        for k, since in list(self.since.items()):
            if now - since > STUCK:
                self.long_done = True
                self.release(k)

    def log(self, k, what):
        if DEBUG:
            print(NAMES[k], what, flush=True)

def start(g):
    gfstart.start(g)
    g.word(REG_MODE, KEY_MODE); time.sleep(0.1); g.word(REG_STATUS, 0)
    while g.r.wait_edge_events(0):
        g.r.read_edge_events()

DEBUG = '--debug' in sys.argv

def main():
    kb, g = Keyboard(), GF()
    start(g)
    print('keys ready', flush=True)
    buttons = Buttons(kb)
    checked = time.monotonic()
    while True:
        busy = bool(buttons.since)
        if g.r.wait_edge_events(0.05 if busy else 2.0):
            g.r.read_edge_events()
        now = time.monotonic()
        # read on interrupt, while a key is held, and every two seconds as a safety net
        s = g.read(REG_STATUS, 10)
        if s[1] == 0xB0:
            for k in (LEFT, MIDDLE, RIGHT):
                if s[5] & k[0]:
                    buttons.raw(k, bool(s[5] & k[1]), now)
            g.word(REG_STATUS, 0)
        buttons.tick(now)
        if not busy and now - checked > 20:
            checked = now
            if g.rword(REG_MODE) != KEY_MODE:
                print('sensor lost its mode, restarting it', flush=True)
                start(g)

if __name__ == '__main__':
    main()
