#!/usr/bin/env python3
"""A/B/control: speaker only, earpiece only, both outputs off. Everything else identical."""
import math, struct, subprocess, time, re
exec(open('/tmp/alsa-loop.py').read().split("def ucm")[0])
U = '/usr/share/alsa/ucm2/codecs/msm8953-wcd/'
def seq(name):
    return re.findall(r'cset "(.*?)"\n', open(U + name + '.conf').read())
def cset(s):
    name, val = s.rsplit(' ', 1)
    subprocess.run(['amixer', '-q', '-c', '0', 'cset', name.replace("'", ''), val.strip("'")])
subprocess.run(['alsaucm', '-c', 'nokia-nd1', 'set', '_verb', 'HiFi', 'set', '_enadev', 'Mic2'], check=True)
for s in seq('SpeakerDisableSeq') + seq('EarpieceDisableSeq'): cset(s)
for label, on in (('speaker-only', 'Speaker'), ('earpiece-only', 'Earpiece'), ('outputs-off', None), ('speaker-again', 'Speaker')):
    if on:
        for s in seq(on + 'EnableSeq'): cset(s)
    rec = subprocess.Popen(['arecord', '-q', '-D', 'plughw:0,1', '-f', 'S16_LE', '-r', str(R), '-c', '1', '-t', 'raw', '/tmp/rec.raw'])
    time.sleep(1.5)
    p = subprocess.run(['aplay', '-q', '-D', 'plughw:0,0', '/tmp/tone48.wav'], timeout=20)
    time.sleep(0.5); rec.send_signal(2); rec.wait()
    d = open('/tmp/rec.raw', 'rb').read(); x = struct.unpack('<%dh' % (len(d) // 2), d[:len(d) // 2 * 2])
    s_ = R // 4
    e = [goertzel(x[i:i + s_]) for i in range(0, len(x) - s_, s_)]
    print('%-14s rc %d peak %.1f | %s' % (label, p.returncode, max(e), ' '.join('%.0f' % v for v in e)))
    if on:
        for s in seq(on + 'DisableSeq'): cset(s)
