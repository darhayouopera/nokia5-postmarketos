f=/root/stockdt/stock-03.dts
for p in 'gpios = <0xa7 0x00 0x00>' 'gpios = <0xa7 0x01 0x00>' 'gpios = <0xa7 0x02 0x00>'; do grep -n -B8 -A2 "[[:space:]]$p" $f | grep -E "\{|gpios" | head -8; echo --; done
mount -o ro,loop,noload /mnt/d/Nokia5-backup-20261204/system.img /mnt/stocksys || exit 1
rm -rf /root/gx && mkdir -p /root/gx/fw && cp /mnt/stocksys/system/etc/firmware/goodixfp* /root/gx/fw/ && cp /mnt/stocksys/system/vendor/bin/gx_fpd /mnt/stocksys/system/vendor/lib64/hw/fingerprint.goodix.so /mnt/stocksys/system/vendor/lib64/hw/gxfingerprint.default.so /mnt/stocksys/system/vendor/etc/init/hw/init.PLE.fingerprint.goodix.rc /root/gx/
umount /mnt/stocksys
cd /root/gx; ls -l . fw; head -c 20 fw/goodixfp.mdt | od -An -tx1
cat fw/goodixfp.b0* > ta.bin; strings -n 5 ta.bin | grep -iE "spi|chip.?id|nav|key|gf3|gf3[0-9]{2}|sensor.*(type|id)|milan|oswego" | sort -u | head -90
echo == hal; strings -n 5 fingerprint.goodix.so gxfingerprint.default.so gx_fpd | grep -iE "nav.*key|key.*(back|recent|menu)|side.?key|touch.?key|gf_ioc.*key|sendkey" | sort -u | head -30
