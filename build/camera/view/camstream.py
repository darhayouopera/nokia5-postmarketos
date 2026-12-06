#!/usr/bin/env python3
"""Phone side (root): camstream.py front|rear. Streams that camera to stdout as small RGB frames, with a simple auto exposure.
Message: b'ND1C' + <HHHHfI: width, height, exposure, gain, raw mean, payload length> + zlib(RGB)."""
import glob, os, re, signal, struct, subprocess, sys, threading, zlib
import numpy as np

# per camera: sensor name, size, frame blanking for about 10 frames a second, longest exposure in lines,
# largest total gain
CAMERAS = {'front': ('s5k4h8', 1632, 1224, 4776, 5990, 32.0),
           'rear': ('imx258', 2104, 1560, 3220, 4760, 64.0)}
which = sys.argv[1] if sys.argv[1:] else 'front'
NAME, W, H, VBLANK, EXP_MAX, GAIN_MAX = CAMERAS[which]

if subprocess.run('lsmod | grep -q ^nd1_camov', shell=True).returncode:
    sys.stderr.write('camera not loaded yet, loading it\n')
    subprocess.run(['sh', '/usr/lib/nd1-camera/load'], stdout=sys.stderr, timeout=90)
subprocess.run(['pkill', '-f', 'stream-to=-'])
subprocess.run(['sh', '/usr/lib/nd1-camera/pipe.sh', which], check=True, stdout=sys.stderr)
sub = next('/dev/' + os.path.basename(os.path.dirname(p)) for p in glob.glob('/sys/class/video4linux/v4l-subdev*/name')
           if NAME in open(p).read())
fmt = subprocess.run(['v4l2-ctl', '-d', '/dev/video0', '--get-fmt-video'], capture_output=True, text=True).stdout
STRIDE, SIZE = (int(re.search(k + r'\s*:\s*(\d+)', fmt).group(1)) for k in ('Bytes per Line', 'Size Image'))
ORDER = {'pRAA': 'RGGB', 'pgAA': 'GRBG', 'pBAA': 'BGGR', 'pGAA': 'GBRG'}[re.search(r"Pixel Format\s*:\s*'(\w+)'", fmt).group(1)]

def ctrl(text):
    subprocess.run(['v4l2-ctl', '-d', sub, '--set-ctrl=' + text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def apply(total):
    """total = exposure lines x gain; returns (exposure, gain)"""
    exposure = int(min(EXP_MAX, max(total, 16)))
    gain = min(max(total / exposure, 1.0), GAIN_MAX)
    if which == 'front':
        ctrl('exposure=%d,analogue_gain=%d' % (exposure, round(gain * 32)))
    else:                                           # imx258: analogue gain = 512 / (512 - code), then digital
        analogue = min(gain, 16.0)
        ctrl('exposure=%d,analogue_gain=%d,digital_gain=%d' % (exposure, round(512 - 512 / analogue), round(1024 * gain / analogue)))
    return exposure, gain

listing = subprocess.run(['v4l2-ctl', '-d', sub, '--list-ctrls'], capture_output=True, text=True).stdout
VBLANK_DEFAULT = int(re.search(r'vertical_blanking.*default=(\d+)', listing).group(1))
total = 8000.0
ctrl('vertical_blanking=%d' % VBLANK)
exposure, gain = apply(total)
cam = subprocess.Popen(['v4l2-ctl', '-d', '/dev/video0', '--stream-mmap=4', '--stream-to=-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

def stop(*_):
    cam.kill()
    cam.wait()
    ctrl('vertical_blanking=%d' % VBLANK_DEFAULT)      # the driver keeps it: other programs would stay slow
    os._exit(0)

signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGHUP, stop)
latest, ready = [None], threading.Event()

def reader():
    while True:
        b = cam.stdout.read(SIZE)
        if len(b) < SIZE:
            sys.stderr.write('camera stream ended\n')
            stop()
        latest[0] = b
        ready.set()

def watch_stdin():
    while os.read(0, 64):
        pass
    stop()

threading.Thread(target=reader, daemon=True).start()
threading.Thread(target=watch_stdin, daemon=True).start()
n = 0
while True:
    if not ready.wait(8):
        sys.stderr.write('no frames from the camera\n')
        stop()
    ready.clear()
    a = np.frombuffer(latest[0], np.uint8)[:STRIDE * H].reshape(H, STRIDE)[:, :W * 5 // 4]
    p = a.reshape(H, W // 4, 5)[:, :, :4].reshape(H, W).astype(np.float32)
    def small(q):                                   # 2x2 average of one colour plane
        return (q[0::2, 0::2] + q[1::2, 0::2] + q[0::2, 1::2] + q[1::2, 1::2]) / 4
    cell = [p[0::2, 0::2], p[0::2, 1::2], p[1::2, 0::2], p[1::2, 1::2]]
    r, b = cell[ORDER.index('R')], cell[ORDER.index('B')]
    g = sum(c for c, k in zip(cell, ORDER) if k == 'G') / 2
    rgb = np.stack([small(r), small(g), small(b)], axis=2) - 16.0
    np.clip(rgb, 0, None, out=rgb)
    mean = float(p.mean())
    m = rgb.reshape(-1, 3).mean(0) + 0.5
    rgb *= np.clip(m[1] / m, 0.5, 3.0)              # grey world white balance
    top = max(float(np.percentile(rgb[::4, ::4], 99)), 24.0)
    out = (np.clip(rgb / top, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    data = zlib.compress(out.tobytes(), 1)
    try:
        sys.stdout.buffer.write(b'ND1C' + struct.pack('<HHHHfI', out.shape[1], out.shape[0], exposure, round(gain * 10), mean, len(data)) + data)
        sys.stdout.buffer.flush()
    except OSError:
        stop()
    n += 1
    if n % 3 == 0:                                  # auto exposure: aim for a raw mean of about 60
        k = float(np.clip((60 - 16) / max(mean - 16, 0.7), 0.5, 2.0))
        if abs(k - 1) > 0.12:
            new = float(np.clip(total * k, 64, EXP_MAX * GAIN_MAX))
            if new != total:
                total = new
                exposure, gain = apply(total)
