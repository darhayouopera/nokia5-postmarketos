#!/bin/bash
# Read the factory audio routing (mixer paths) from the backed-up system image, read-only.
m=/root/nd1/stocksys
mkdir -p $m
mountpoint -q $m || mount -o ro,loop,noload /mnt/d/Nokia5-backup-20261204/system.img $m || { echo mount failed; file -s /mnt/d/Nokia5-backup-20261204/system.img; exit 1; }
find $m -iname 'mixer_paths*.xml' | head
f=$(find $m -iname 'mixer_paths_mtp.xml' | head -1)
[ -n "$f" ] || f=$(find $m -iname 'mixer_paths*.xml' | head -1)
echo "== $f"
python3 - "$f" <<'EOF'
import sys, xml.etree.ElementTree as E
r = E.parse(sys.argv[1]).getroot()
paths = {p.get('name'): p for p in r.findall('path')}
def dump(n, depth=0):
    p = paths.get(n)
    if p is None or depth > 3: return
    for c in p:
        if c.tag == 'ctl': print('  ' * depth, c.get('name'), '=', c.get('value'))
        else: print('  ' * depth, '->', c.get('name')); dump(c.get('name'), depth + 1)
for n in ['speaker', 'deep-buffer-playback speaker', 'low-latency-playback speaker', 'handset', 'headphones', 'handset-mic', 'speaker-mic']:
    print('###', n); dump(n)
EOF
ls $(dirname $f) | grep -iE 'audio|platform_info' | head
grep -rlI -iE 'tfa98|spk.?amp|ext.?amp' $m/etc $m/vendor/etc $m/system/etc $m/system/vendor/etc 2>/dev/null | head
find $m -iname '*tfa*' -o -iname '*.cnt' -o -iname '*amp*.bin' 2>/dev/null | head
umount $m
