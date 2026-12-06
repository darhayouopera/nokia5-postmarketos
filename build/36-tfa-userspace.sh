#!/bin/bash
# How the factory Android drove the TFA9891: device nodes and bus settings in its audio libraries.
m=/root/nd1/stocksys
mount -o ro,loop,noload /mnt/d/Nokia5-backup-20261204/system.img $m || exit 1
cd $m/system
f=$(grep -rlaE 'tfa98|Tfa9891|NXPsmartamp' vendor/lib vendor/lib64 lib lib64 bin vendor/bin etc/init vendor/etc/init 2>/dev/null | head -12)
echo "$f"
for x in $f; do echo "== $x"; strings -n 5 $x | grep -E '/dev/[a-z0-9_-]*(i2c|tfa|smart)|i2c-[0-9]|I2C.*(slave|addr)|NXPsmartamp/|persist.*tfa|gpio|\.cnt' | sort -u | head -14; done
grep -rhE 'i2c-[0-9]|tfa|smartamp' etc/init vendor/etc/init vendor/etc/ueventd* ueventd* 2>/dev/null | head
cd /; umount $m
