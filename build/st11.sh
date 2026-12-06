f=/root/stockdt/stock-03.dts
echo "== stock spi nodes"; awk '/^\t+spi@[0-9a-f]+ \{/{p=1;n=0} p{print; n++; if(n>26)p=0}' $f | grep -E "spi@|status|compatible|qcom,master-id|cs-gpios|goodix|spi-max" | head -50
echo "== stock spi pinmux"; grep -nE 'function = "blsp.*spi' -B6 $f | grep -E "pins =|function|\{" | head -60
mount -o ro,loop,noload /mnt/d/Nokia5-backup-20261204/system.img /mnt/stocksys || exit 1
cd /mnt/stocksys; echo "== goodix files"; find . -iname "*goodix*" -o -iname "*gfp*" -o -iname "gf*.so" -o -iname "*gx_fp*" -o -iname "*fingerprint*.so" 2>/dev/null | head -40; ls vendor | head; cd /; umount /mnt/stocksys
ls /mnt/d/Nokia5-backup-20261204/*vendor* 2>/dev/null
for p in modem system persist; do echo "== $p"; strings -n 6 /mnt/d/Nokia5-backup-20261204/$p.img 2>/dev/null | grep -iE "^(goodixfp|gfp_ta|goodix.*\.(mdt|b0[0-9]|so))|fingerprint\.[a-z0-9_]+\.so|QSEE_SPI|gf_hal|goodix.*key" | sort | uniq -c | head -15; done
