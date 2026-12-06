#!/bin/bash
# Where does the factory system put the TFA9891: search all stock device trees and the stock kernel.
cd /root/stockdt
grep -lniE 'tfa|smartpa|smart-pa|nxp,.*amp' *.dts | head
grep -n -B6 -A6 'reg = <0x3[4-7]>;' stock-03.dts | grep -E 'compatible|\{|gpio|reg = ' | head -30
mkdir -p /root/nd1/stockk && cd /root/nd1/stockk
python3 - <<'EOF'
import zlib, re
d = open('/mnt/d/Nokia5-backup-20261204/boot-full.img', 'rb').read()
i = d.find(b'\x1f\x8b\x08')
k = None
while i >= 0:
    try:
        o = zlib.decompressobj(31); k = o.decompress(d[i:])
        if len(k) > 5_000_000: break
    except Exception: pass
    i = d.find(b'\x1f\x8b\x08', i + 1)
if not k:
    k = d[4096:]
open('kernel', 'wb').write(k)
print('kernel bytes', len(k))
s = [m.group().decode() for m in re.finditer(rb'[ -~]{5,}', k)]
hits = [x for x in s if re.search(r'tfa9|smartamp|smart_amp|tfa_|TFA', x)]
print(len(hits)); print('\n'.join(hits[:60]))
EOF
