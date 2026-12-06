#!/usr/bin/env python3
"""Direct ALSA acoustic test (as root): tone on an output, record a real microphone, report 1 kHz level over time."""
import math, struct, subprocess, time, wave
R = 48000
def tone(path, sec):
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
    w.writeframes(b''.join(struct.pack('<h', int(9000 * math.sin(2 * math.pi * 1000 * i / R))) for i in range(int(R * sec))))
    w.close()
def goertzel(x):
    k = 2 * math.cos(2 * math.pi * 1000 / R); a = b = 0.0
    for v in x: a, b = v + k * a - b, a
    return math.sqrt(max(a * a + b * b - k * a * b, 0)) / max(len(x), 1)
tone('/tmp/tone48.wav', 2)
def ucm(*a): subprocess.run(['alsaucm', '-c', 'nokia-nd1', 'set', '_verb', 'HiFi'] + list(a), check=True)
for out in ('Speaker', 'Earpiece'):
    for mic in ('Mic1', 'Mic2'):
        ucm('set', '_enadev', out, 'set', '_enadev', mic)
        subprocess.run(['amixer', '-q', '-c', '0', 'cset', "name=DEC1 Volume", '100'])
        rec = subprocess.Popen(['arecord', '-q', '-D', 'plughw:0,1', '-f', 'S16_LE', '-r', str(R), '-c', '1', '-t', 'raw', '/tmp/rec.raw'])
        time.sleep(2)
        p = subprocess.run(['aplay', '-q', '-D', 'plughw:0,0', '/tmp/tone48.wav'], timeout=20)
        time.sleep(1)
        rec.send_signal(2); rec.wait()
        d = open('/tmp/rec.raw', 'rb').read(); x = struct.unpack('<%dh' % (len(d) // 2), d[:len(d) // 2 * 2])
        s = R // 4
        e = [goertzel(x[i:i + s]) for i in range(0, len(x) - s, s)]
        print(out, mic, 'rc', p.returncode, rec.returncode, '| 1kHz:', ' '.join('%.0f' % v for v in e))
        ucm('set', '_disdev', out, 'set', '_disdev', mic) if False else None
        subprocess.run(['alsaucm', '-c', 'nokia-nd1', 'reset'])
import os; os.remove('/tmp/rec.raw')
