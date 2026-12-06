#!/usr/bin/env python3
"""Live view of the Nokia 5 fingerprint sensor. Frames come over SSH and are only held in memory:
nothing is saved on this PC."""
import array, base64, os, queue, subprocess, sys, threading
import tkinter as tk

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(HERE)
KEY = os.path.expanduser('~/.ssh/nokia5_ed25519')
HOST = sys.argv[1] if len(sys.argv) > 1 else 'user@192.168.1.186'
SSH = ['-i', KEY, '-o', 'ConnectTimeout=8', '-o', 'ServerAliveInterval=5', '-o', 'BatchMode=yes']
W, H, ZOOM = 128, 60, 6
NOWINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

def words(b):
    a = array.array('H', b)
    if sys.byteorder == 'little':
        a.byteswap()
    return list(a)          # full 16 bits: readings go well past 4095

def median(v):
    s = sorted(v); return s[len(s) // 2]

def stretch(v):
    s = sorted(v); lo, hi = s[len(s) // 50], s[-len(s) // 50 - 1]
    k = 255 / max(1, hi - lo)
    return bytes(max(0, min(255, int((x - lo) * k))) for x in v)

def render(base, frame):
    """finger minus background; then two views: plain, and with slow changes removed to bring out ridges"""
    used = [x for x in range(W) if any(base[y * W + x] for y in range(H))]     # the first columns are empty
    rows = list(range(1, H))                                                    # row 0 is blank
    w, h = len(used), len(rows)
    d = [[base[y * W + x] - frame[y * W + x] for x in used] for y in rows]
    cm = [median([d[y][x] for y in range(h)]) for x in range(w)]
    flat = [[d[y][x] - cm[x] for x in range(w)] for y in range(h)]
    def local(y, x, r):
        v = [flat[j][i] for j in range(max(0, y - r), min(h, y + r + 1)) for i in range(max(0, x - r), min(w, x + r + 1))]
        return sum(v) / len(v)
    sharp = [local(y, x, 1) - local(y, x, 5) for y in range(h) for x in range(w)]
    plain = [d[y][x] for y in range(h) for x in range(w)]
    return w, h, stretch(plain), stretch(sharp)

class App:
    def __init__(self, root):
        self.root, self.base, self.n, self.q, self.proc = root, None, 0, queue.Queue(), None
        root.title('Nokia 5: сканер отпечатков')
        self.status = tk.Label(root, text='Подключаюсь к телефону...', font=('Segoe UI', 16))
        self.status.pack(padx=12, pady=8)
        self.labels = []
        for title in ('палец минус фон', 'выделенные линии'):
            tk.Label(root, text=title).pack()
            lab = tk.Label(root, bg='#444', width=100, height=20); lab.pack(padx=12, pady=6); self.labels.append(lab)
        root.protocol('WM_DELETE_WINDOW', self.close)
        threading.Thread(target=self.reader, daemon=True).start()
        root.after(100, self.poll)

    def reader(self):
        try:
            files = [os.path.join(HERE, 'gfstream.py'), os.path.join(HERE, 'gfstream.sh'),
                     os.path.join(BUILD, 'spi', 'gfspi.py'), os.path.join(BUILD, 'nd1_spigpio.ko')]
            subprocess.run(['ssh'] + SSH + [HOST, 'mkdir -p /tmp/nd1view'], check=True, creationflags=NOWINDOW)
            subprocess.run(['scp', '-q'] + SSH + files + [HOST + ':/tmp/nd1view/'], check=True, creationflags=NOWINDOW)
            self.proc = subprocess.Popen(['ssh'] + SSH + [HOST, "sed -i 's/\\r$//' /tmp/nd1view/*.sh; sudo sh /tmp/nd1view/gfstream.sh"],
                                         stdout=subprocess.PIPE, creationflags=NOWINDOW)
            for line in self.proc.stdout:
                self.q.put(line.decode('utf-8', 'replace').rstrip())
            self.q.put('MSG Связь с телефоном закрыта')
        except Exception as e:
            self.q.put('MSG Ошибка: %s' % e)

    def poll(self):
        while not self.q.empty():
            kind, _, rest = self.q.get().partition(' ')
            if kind == 'MSG':
                self.status['text'] = rest; print(rest, flush=True)
            elif kind == 'BASE':
                self.base = words(base64.b64decode(rest)); print('фон получен', flush=True)
            elif kind == 'FRAME' and self.base:
                self.n += 1
                w, h, *views = render(self.base, words(base64.b64decode(rest)))
                for lab, pix in zip(self.labels, views):
                    img = tk.PhotoImage(data=b'P5 %d %d 255\n' % (w, h) + pix, format='PPM').zoom(ZOOM)
                    lab.configure(image=img, width=w * ZOOM, height=h * ZOOM); lab.image = img
                print('кадр %d показан' % self.n, flush=True)
        self.root.after(100, self.poll)

    def close(self):
        if self.proc:
            self.proc.kill()          # the phone side notices and gives the keys back
        self.root.destroy()

if __name__ == '__main__':
    root = tk.Tk(); App(root); root.mainloop()
