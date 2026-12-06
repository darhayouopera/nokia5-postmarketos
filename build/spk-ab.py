#!/usr/bin/env python3
"""Loudspeaker through the TFA9891: route on / route off / on again, measured with the secondary microphone."""
import math, struct, subprocess, time, wave
exec(open('/tmp/alsa-loop.py').read().split("def ucm")[0])
def cset(n, v): subprocess.run(['amixer', '-q', '-c', '0', 'cset', 'name=' + n, v], check=True)
names = subprocess.run(['amixer', '-c', '0', 'controls'], capture_output=True, text=True).stdout
print([l.split("name=")[1] for l in names.split('\n') if 'QUAT' in l and 'MultiMedia1' in l or 'Speaker Amp' in l])
subprocess.run(['alsaucm', '-c', 'nokia-nd1', 'set', '_verb', 'HiFi', 'set', '_enadev', 'Mic2'], check=True)
cset('PRI_MI2S_RX Audio Mixer MultiMedia1', '0')
cset('Speaker Amp Amp Input', 'Left')
for label, on in (('speaker-on', 1), ('route-off', 0), ('speaker-again', 1)):
    cset('QUAT_MI2S_RX Audio Mixer MultiMedia1', str(on))
    rec = subprocess.Popen(['arecord', '-q', '-D', 'plughw:0,1', '-f', 'S16_LE', '-r', str(R), '-c', '1', '-t', 'raw', '/tmp/rec.raw'])
    time.sleep(1.5)
    p = subprocess.run(['aplay', '-q', '-D', 'plughw:0,0', '/tmp/tone48.wav'], timeout=20, capture_output=True, text=True)
    time.sleep(0.5); rec.send_signal(2); rec.wait()
    d = open('/tmp/rec.raw', 'rb').read(); x = struct.unpack('<%dh' % (len(d) // 2), d[:len(d) // 2 * 2])
    s = R // 4
    e = [goertzel(x[i:i + s]) for i in range(0, len(x) - s, s)]
    print('%-14s rc %d %s peak %.1f | %s' % (label, p.returncode, p.stderr.strip()[:80], max(e), ' '.join('%.0f' % v for v in e)))
cset('QUAT_MI2S_RX Audio Mixer MultiMedia1', '0')
import os; os.remove('/tmp/rec.raw')
