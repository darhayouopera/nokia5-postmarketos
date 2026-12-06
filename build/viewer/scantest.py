#!/usr/bin/env python3
"""Does the sensor tell one finger from another? Enrol one finger, then compare further touches.
Frames are held in memory only; scores.txt receives numbers, never images."""
import base64, os, time
import numpy as np
import tkinter as tk
import scanview
from scanview import App, words, W, H, ZOOM

ENROL = 8
SCORES = os.path.join(scanview.HERE, 'scores.txt')

def box(a, r):
    p = np.pad(a, r, mode='edge')
    c = np.pad(p.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    k = 2 * r + 1
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)

def prepare(base, frame):
    """finger minus background, without column/row offsets, band-pass filtered, unit variance"""
    b = np.array(base, float).reshape(H, W); f = np.array(frame, float).reshape(H, W)
    used = np.flatnonzero(b.any(axis=0))
    d = (b - f)[1:, used]
    d -= np.median(d, axis=0)
    d -= np.median(d, axis=1)[:, None]
    d = box(d, 1) - box(d, 5)
    s = d.std() or 1.0
    d = np.clip(d / s, -3, 3)
    d -= d.mean()
    return d / (d.std() or 1.0)

def score(a, b):
    """best normalised correlation over shifts that keep at least half of the frame in common"""
    h, w = a.shape
    size = (2 * h, 2 * w)
    F = lambda x: np.fft.rfft2(x, size)
    corr = lambda x, y: np.fft.irfft2(F(x) * np.conj(F(y)), size)
    m = np.ones_like(a)
    num, ea, eb, n = corr(a, b), corr(a * a, m), corr(m, b * b), corr(m, m)
    dy = np.minimum(np.arange(2 * h), 2 * h - np.arange(2 * h))[:, None]
    dx = np.minimum(np.arange(2 * w), 2 * w - np.arange(2 * w))[None, :]
    ok = (n >= 0.5 * h * w) & (dy <= h // 2) & (dx <= w // 3)
    return float(np.max(np.where(ok, num / np.sqrt(np.maximum(ea * eb, 1e-9)), -1)))

class Test(App):
    def __init__(self, root):
        self.templates, self.same, self.other = [], [], []
        super().__init__(root)
        root.title('Nokia 5: проверка узнавания пальца')
        for widget in root.pack_slaves()[1:3]:      # the plain view is not needed here
            widget.pack_forget()
        self.mine = tk.BooleanVar(value=True)
        row = tk.Frame(root); row.pack()
        for text, val in (('Сейчас прикладываю СВОЙ записанный палец', True), ('Сейчас прикладываю ДРУГОЙ палец', False)):
            tk.Radiobutton(row, text=text, variable=self.mine, value=val, font=('Segoe UI', 11)).pack(anchor='w')
        self.info = tk.Label(root, text='Сначала запись: %d касаний одним пальцем, каждый раз чуть сдвигая' % ENROL,
                             font=('Segoe UI', 12), wraplength=760, justify='left')
        self.info.pack(padx=12, pady=8)
        open(SCORES, 'w', encoding='utf-8').write('started %s\n' % time.strftime('%T'))

    def log(self, line):
        print(line, flush=True)
        with open(SCORES, 'a', encoding='utf-8') as f:
            f.write(line + '\n')

    def poll(self):
        while not self.q.empty():
            kind, _, rest = self.q.get().partition(' ')
            if kind == 'MSG':
                self.status['text'] = rest
            elif kind == 'BASE':
                self.base = words(base64.b64decode(rest)); self.log('background received')
            elif kind == 'FRAME' and self.base:
                self.frame(prepare(self.base, words(base64.b64decode(rest))))
        self.root.after(100, self.poll)

    def frame(self, img):
        h, w = img.shape
        pix = np.clip(128 + img * 45, 0, 255).astype(np.uint8).tobytes()
        pic = tk.PhotoImage(data=b'P5 %d %d 255\n' % (w, h) + pix, format='PPM').zoom(ZOOM)
        self.labels[1].configure(image=pic, width=w * ZOOM, height=h * ZOOM); self.labels[1].image = pic
        best = max((score(img, t) for t in self.templates), default=None)
        if len(self.templates) < ENROL:
            self.templates.append(img)
            self.log('enrol %d best-to-earlier %s' % (len(self.templates), '-' if best is None else '%.3f' % best))
            self.info['text'] = ('Записано %d из %d' % (len(self.templates), ENROL) if len(self.templates) < ENROL else
                                 'Запись готова. Теперь по 6 касаний СВОИМ пальцем и ДРУГИМИ, не забывайте переключатель.')
            return
        mine = self.mine.get()
        group = self.same if mine else self.other
        group.append(best)
        self.log('test %s %.3f' % ('same' if mine else 'other', best))
        text = 'Последнее касание (%s): сходство %.3f\n' % ('свой' if mine else 'другой', best)
        for name, v in (('свой палец', self.same), ('другие', self.other)):
            if v:
                text += '%s: %d касаний, от %.3f до %.3f, среднее %.3f\n' % (name, len(v), min(v), max(v), sum(v) / len(v))
        if len(self.same) >= 5 and len(self.other) >= 5:
            good = sum(s > max(self.other) for s in self.same)
            text += 'Свой палец выше любого чужого: %d из %d' % (good, len(self.same))
        self.info['text'] = text

if __name__ == '__main__':
    root = tk.Tk(); Test(root)
    root.mainloop()
