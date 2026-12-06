#!/usr/bin/env python3
"""Play a 1 kHz tone on the earpiece while recording the microphones, then compare 1 kHz energy."""
import math, struct, subprocess, time, wave, os
R = 44100
def tone(path, sec, f=1000):
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
    w.writeframes(b''.join(struct.pack('<h', int(14000 * math.sin(2 * math.pi * f * i / R))) for i in range(int(R * sec))))
    w.close()
def goertzel(x, f):
    k = 2 * math.cos(2 * math.pi * f / R); a = b = 0.0
    for v in x: a, b = v + k * a - b, a
    return math.sqrt(max(a * a + b * b - k * a * b, 0)) / max(len(x), 1)
tone('/tmp/tone.wav', 2)
subprocess.run(['pactl', 'set-sink-volume', '@DEFAULT_SINK@', '80%'])
subprocess.run(['pactl', 'set-source-volume', '@DEFAULT_SOURCE@', '100%'])
for src in ('Mic1', 'Mic2'):
    subprocess.run(['pactl', 'set-card-profile', 'alsa_card.platform-c051000.sound-card', 'HiFi (Earpiece, %s)' % src])
    time.sleep(1)
    rec = subprocess.Popen(['parecord', '--rate=44100', '--channels=1', '--format=s16le', '--raw', '/tmp/rec.raw'])
    time.sleep(2.5)
    p = subprocess.run(['paplay', '/tmp/tone.wav'], timeout=15)
    time.sleep(1)
    rec.terminate(); rec.wait()
    d = open('/tmp/rec.raw', 'rb').read(); x = struct.unpack('<%dh' % (len(d) // 2), d[:len(d) // 2 * 2])
    step = R // 4
    e = [goertzel(x[i:i + step], 1000) for i in range(0, len(x) - step, step)]
    rms = math.sqrt(sum(v * v for v in x) / max(len(x), 1))
    print(src, 'samples', len(x), 'rms %.0f' % rms, 'play rc', p.returncode)
    print('  1kHz per 250ms:', ' '.join('%.0f' % v for v in e))
subprocess.run(['pactl', 'set-card-profile', 'alsa_card.platform-c051000.sound-card', 'HiFi (Earpiece, Mic1)'])
