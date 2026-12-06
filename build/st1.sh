ls /root/stockdt/
f=/root/stockdt/stock-03.dts
echo "== touch nodes"; grep -niE "novatek|nvt|synaptics|ft5x|focaltech|goodix|gf3|fpc|fingerprint|virtual.?key|touchkey|button|capkey|sx93|abov|cypress" $f | head -60
mkdir -p /root/stockk; cd /root/stockk
python3 - <<'P'
import zlib,struct
d=open('/mnt/d/Nokia5-backup-20261204/boot.img','rb').read()
ks=struct.unpack('<I',d[8:12])[0]; pg=struct.unpack('<I',d[36:40])[0]
k=d[pg:pg+ks]
i=k.find(b'\x1f\x8b\x08')
o=zlib.decompressobj(31).decompress(k[i:]) if i>=0 else k
open('Image','wb').write(o); print(len(o))
P
strings -n 5 Image > strings.txt
echo "== kernel strings"; grep -niE "nvt|novatek|nt36|nt112" strings.txt | head -150
echo "== keys"; grep -niE "virtualkeys|touch_?key|nokia.*key|fih.*(touch|key|fp)|gf318|goodix_fp|gf_spi|fpc1" strings.txt | head -60
which vmlinux-to-elf kallsyms-finder; pip list 2>/dev/null | grep -i vmlinux
