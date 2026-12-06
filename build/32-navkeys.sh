#!/bin/bash
# How did Android get the capacitive keys: key layouts in the system image and the Novatek code in the stock kernel.
m=/root/nd1/stocksys
mount -o ro,loop,noload /mnt/d/Nokia5-backup-20261204/system.img $m || exit 1
echo "--- keylayouts"
ls $m/system/usr/keylayout $m/system/vendor/usr/keylayout $m/system/usr/idc $m/system/vendor/usr/idc 2>/dev/null | grep -viE 'Vendor_|^$'
for f in $(ls $m/system/usr/keylayout/*{nvt,NVT,novatek,gf,goodix,fih,virtual}* $m/system/vendor/usr/keylayout/*.kl 2>/dev/null); do echo "== $f"; grep -v '^#' $f | grep -E 'key' | head -12; done
umount $m
echo "--- stock kernel strings"
python3 - <<'EOF'
import re
k = open('/root/nd1/stockk/kernel', 'rb').read()
s = [(m.start(), m.group().decode()) for m in re.finditer(rb'[ -~]{4,}', k)]
pat = re.compile(r'nvt|NVT|novatek|virtualkey|cap_?key|touchkey|key_array|gf318|goodix', re.I)
hits = [x for _, x in s if pat.search(x)]
seen = []
for h in hits:
    if h not in seen and re.search(r'key|button|virtual|gf318|input', h, re.I): seen.append(h)
print('\n'.join(seen[:60]))
EOF
