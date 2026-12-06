#!/usr/bin/env python3
"""Summarise the hands-on recording made by watch.sh."""
import struct, subprocess, re
d = '/var/log/nd1-watch/'
for n in ['nd1-nvt-ts', 'pm8941_pwrkey', 'pm8941_resin', 'gpio-keys']:
    b = open(d + n + '.bin', 'rb').read()
    keys = {}; ys = []; xs = []
    for i in range(0, len(b) - 23, 24):
        sec, us, t, c, v = struct.unpack_from('<qqHHi', b, i)
        if t == 1 and v == 1: keys[c] = keys.get(c, 0) + 1
        if t == 3 and c == 53: xs.append(v)
        if t == 3 and c == 54: ys.append(v)
    print(n, 'events', len(b) // 24, 'key presses', keys, ('y %d..%d x %d..%d, y>1270: %d' % (min(ys), max(ys), min(xs), max(xs), sum(y > 1270 for y in ys))) if ys else '')
log = subprocess.run(['dmesg'], capture_output=True, text=True).stdout
k = [l for l in log.split('\n') if 'key bytes' in l]
print('key byte changes:', len(k), sorted(set(l.split('key bytes')[1].strip() for l in k))[:20])
print('nvt errors:', sum('nvt-ts' in l and 'Error' in l for l in log.split('\n')))
prev = None
for l in open(d + 'state.log'):
    s = ' '.join(l.split()[1:3] + l.split()[3:4])
    if s != prev: print(l.strip()); prev = s
print('--- display errors')
print('\n'.join([l[:160] for l in log.split('\n') if re.search(r'dsi|mdp|dpu|panel', l, re.I) and re.search(r'error|fail|timeout|warn', l, re.I)][-8:]))
