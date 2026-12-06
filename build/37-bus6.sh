#!/bin/bash
cd /root/stockdt
echo "--- aliases"; awk '/^\taliases \{/,/^\t\};/' stock-03.dts | grep -E 'i2c|spi'
echo "--- bus 6 node"; grep -n 'i2c@7af6000\|i2c@7af8000\|i2c@78b8000\|i2c@7af7000' stock-03.dts | head
m=/root/nd1/stocksys
mount -o ro,loop,noload /mnt/d/Nokia5-backup-20261204/system.img $m || exit 1
cd $m/system
for f in $(grep -rl 'i2c-6\|smartamp' etc/init vendor/etc/init vendor/bin/*.sh etc/*.sh init* 2>/dev/null | head -12); do echo "== $f"; grep -vE '^\s*#|^\s*$' $f | head -25; done
cd /; umount $m
