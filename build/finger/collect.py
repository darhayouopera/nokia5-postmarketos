#!/usr/bin/env python3
"""Collect training frames on the phone: 20 touches of the owner's finger, then 20 of other fingers.
Stored only in /var/lib/nd1-finger (root only). Tiny tick = ready, long buzz = accepted, three = switch to other fingers."""
import os, time
from gfsensor import *
from haptic import buzz

OUT = '/var/lib/nd1-finger/data.npz'
PLAN = (('own', 20, 'СВОЙ палец'), ('other', 20, 'ДРУГОЙ палец'))

os.makedirs(os.path.dirname(OUT), mode=0o700, exist_ok=True)
g = GFSPI(4000000)
try:
    notify('Не касайтесь сканера 5 секунд'); time.sleep(5)
    base = grab(g, BASE_MODE, 10)
    assert base is not None, 'no background frame'
    data = {'own': [], 'other': []}
    end = time.time() + 1500
    for kind, count, label in PLAN:
        if kind == 'other':
            buzz(400, 400, 400, gap=0.3)
            notify('Теперь ДРУГИЕ пальцы (можно обе руки)'); print('=== Теперь ДРУГИЕ пальцы ===', flush=True); time.sleep(6)
        while len(data[kind]) < count and time.time() < end:
            n = len(data[kind]) + 1
            def armed():
                notify('ПРИКЛАДЫВАЙТЕ %s: %d из %d' % (label, n, count))
                print('прикладывайте %s: %d из %d' % (label, n, count), flush=True)
                buzz(40)                                  # tiny tick: the sensor is ready
            f = grab(g, FINGER_MODE, 120, armed)
            if f is None:
                continue
            data[kind].append(f)
            buzz(300)                                     # long buzz: accepted, lift the finger
            fd = os.open(OUT, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, 'wb') as fh:
                np.savez(fh, base=base, own=np.array(data['own']), other=np.array(data['other']))
            print(time.strftime('%T'), '  принято (%s %d). Уберите палец' % (kind, n), flush=True)
            time.sleep(2)
    buzz(500)
    notify('Готово: %d своих, %d других. Спасибо!' % (len(data['own']), len(data['other'])))
    print('done', len(data['own']), len(data['other']), flush=True)
finally:
    g.off()
