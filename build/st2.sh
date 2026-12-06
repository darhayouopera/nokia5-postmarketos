f=/root/stockdt/stock-03.dts
sed -n '6235,6285p;8478,8500p;11968,11995p' $f
ls -l /mnt/d/Nokia5-backup-20261204/boot.img /mnt/d/Nokia5-backup-20261204/boot-full.img /mnt/d/Nokia5-backup-20261204/recovery.img
mkdir -p /root/stockk; cd /root/stockk
python3 - <<'P'
import zlib,struct
for n in ('boot-full','boot','recovery','ftmboot'):
    d=open('/mnt/d/Nokia5-backup-20261204/%s.img'%n,'rb').read()
    j=d.find(b'ANDROID!'); print(n,len(d),d[:8],j)
    if j<0: continue
    d=d[j:]
    ks=struct.unpack('<I',d[8:12])[0]; pg=struct.unpack('<I',d[36:40])[0]
    k=d[pg:pg+ks]; i=k.find(b'\x1f\x8b\x08'); print(ks,pg,i,k[:8])
    if ks<1000000: continue
    o=zlib.decompressobj(31).decompress(k[i:]) if 0<=i<4096 else k
    open('Image-'+n,'wb').write(o); print(len(o))
P
for i in Image-*; do echo "== $i"; strings -n 4 $i > $i.str; grep -ciE "nvt|novatek" $i.str; done
i=$(ls -S Image-*.str | head -1); grep -niE "nvt|novatek" $i | head -150; echo ==K; grep -niE "virtualkeys|touch_?key|gf318|button-backlight|key_backlight|capacitive" $i | head -40
