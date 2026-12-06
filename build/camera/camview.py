#!/usr/bin/env python3
"""PC side: live view of the Nokia 5 cameras over SSH.  Run:  python camview.py
Nothing is saved unless you press the save button (pictures go to the folder 'shots').
--check N [front|rear]: no window, receive N frames and print numbers only."""
import os, queue, struct, subprocess, sys, threading, time, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
HOST = os.environ.get('NOKIA', 'user@192.168.1.186')
SSH = ['-i', os.path.expanduser('~/.ssh/nokia5_ed25519'), '-o', 'ConnectTimeout=8', '-o', 'BatchMode=yes', '-o', 'ServerAliveInterval=5']
NOWINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

def connect(which='front'):
    subprocess.run(['scp', '-q'] + SSH + [os.path.join(HERE, 'view', 'camstream.py'), HOST + ':/tmp/camstream.py'], check=True, creationflags=NOWINDOW)
    return subprocess.Popen(['ssh'] + SSH + [HOST, 'sudo systemd-inhibit --what=sleep:idle --who=camview --why=camera python3 -I /tmp/camstream.py ' + which],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=NOWINDOW)

def exact(f, n):
    b = f.read(n)
    if len(b) < n:
        raise EOFError
    return b

def frames(proc):
    while True:
        head = exact(proc.stdout, 20)
        assert head[:4] == b'ND1C', head
        w, h, exp, gain, mean, size = struct.unpack('<HHHHfI', head[4:])
        yield w, h, exp, gain, mean, zlib.decompress(exact(proc.stdout, size))

def drain(proc, log):
    for line in proc.stderr:
        log.append(line.decode('utf-8', 'replace').rstrip())
        del log[:-30]

def check(count, which='front'):
    proc, log, t0 = connect(which), [], time.time()
    threading.Thread(target=drain, args=(proc, log), daemon=True).start()
    threading.Timer(120, proc.kill).start()
    try:
        for i, (w, h, exp, gain, mean, rgb) in enumerate(frames(proc), 1):
            if i == 1:
                t0 = time.time()
            if i % 5 == 0 or i == 1:
                print('frame %3d  %dx%d  exposure %4d gain %5.1f  raw mean %.1f' % (i, w, h, exp, gain / 10, mean))
            if i >= count:
                print('%.1f frames a second' % ((i - 1) / max(time.time() - t0, 0.01)))
                break
    except EOFError:
        print('stream ended:', *log[-8:], sep='\n')
    proc.kill()
    sys.stdout.flush()
    os._exit(0)

def turn(rgb, w, h, quarter, mirror):
    rows = [rgb[y * w * 3:(y + 1) * w * 3] for y in range(h)]
    pix = [[r[i:i + 3] for i in range(0, w * 3, 3)] for r in rows]
    for _ in range(quarter % 4):
        pix = [list(c) for c in zip(*pix[::-1])]        # a quarter turn clockwise
    if mirror:
        pix = [r[::-1] for r in pix]
    return len(pix[0]), len(pix), b''.join(b''.join(r) for r in pix)

def window():
    import tkinter as tk
    root = tk.Tk()
    root.title('Nokia 5: камеры')
    status = tk.StringVar(value='Подключаюсь к телефону (первый запуск до минуты)...')
    picture = tk.Label(root, bg='black')
    picture.pack(padx=8, pady=8)
    tk.Label(root, textvariable=status, wraplength=600, justify='left').pack(padx=8)
    TURN = {'front': (3, True), 'rear': (1, False)}
    state = {'which': 'rear', 'quarter': 1, 'mirror': False, 'shot': None, 'proc': None, 'run': 0}
    q, log = queue.Queue(maxsize=1), []

    def reader(run, which):
        try:
            time.sleep(1.5 if run else 0)                       # let the previous stream end on the phone
            if run != state['run']:
                return
            state['proc'] = proc = connect(which)
            threading.Thread(target=drain, args=(proc, log), daemon=True).start()
            for f in frames(proc):
                if run != state['run']:
                    proc.kill()
                    return
                if q.full():
                    try:
                        q.get_nowait()
                    except queue.Empty:
                        pass
                q.put((run, f))
        except Exception as e:
            log.append(repr(e))
        q.put((run, None))

    def start():
        threading.Thread(target=reader, args=(state['run'], state['which']), daemon=True).start()

    def switch():
        which = 'front' if state['which'] == 'rear' else 'rear'
        state.update(which=which, quarter=TURN[which][0], mirror=TURN[which][1], shot=None, run=state['run'] + 1)
        if state['proc']:
            state['proc'].kill()
        status.set('Переключаю камеру...')
        start()

    def poll():
        root.after(30, poll)
        try:
            run, f = q.get_nowait()
        except queue.Empty:
            return
        if run != state['run']:
            return
        if f is None:
            status.set('Поток остановился. ' + ' | '.join(log[-3:]))
            return
        w, h, exp, gain, mean, rgb = f
        w, h, rgb = turn(rgb, w, h, state['quarter'], state['mirror'])
        img = tk.PhotoImage(data=b'P6 %d %d 255\n' % (w, h) + rgb, format='PPM')
        picture.configure(image=img)
        picture.image = state['shot'] = img
        name = 'задняя' if state['which'] == 'rear' else 'передняя'
        dark = '  —  ОЧЕНЬ ТЕМНО: проверьте, не закрыт ли объектив' if mean < 19 else ''
        status.set('%s камера: экспозиция %d, усиление %.1f, свет %.0f%s' % (name, exp, gain / 10, max(mean - 16, 0), dark))

    def save():
        if state['shot']:
            os.makedirs(os.path.join(HERE, 'shots'), exist_ok=True)
            name = os.path.join(HERE, 'shots', time.strftime('shot-%H%M%S.png'))
            state['shot'].write(name, format='png')
            status.set('Сохранено: ' + name)

    bar = tk.Frame(root)
    bar.pack(pady=8)
    tk.Button(bar, text='Передняя / задняя', command=switch).pack(side='left', padx=4)
    tk.Button(bar, text='Повернуть', command=lambda: state.update(quarter=state['quarter'] + 1)).pack(side='left', padx=4)
    tk.Button(bar, text='Отразить', command=lambda: state.update(mirror=not state['mirror'])).pack(side='left', padx=4)
    tk.Button(bar, text='Сохранить снимок', command=save).pack(side='left', padx=4)

    def close():
        if state['proc']:
            state['proc'].kill()
        root.destroy()

    root.protocol('WM_DELETE_WINDOW', close)
    start()
    root.after(100, poll)
    root.mainloop()

if __name__ == '__main__':
    if sys.argv[1:2] == ['--check']:
        check(int(sys.argv[2]), *sys.argv[3:4])
    window()
