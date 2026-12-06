#!/bin/bash
# Put the nd1 device tree into the image's boot filesystem and let lk2nd pass the screen to Linux.
set -e
src=/mnt/d/Nokia5-images/qcom-msm89x7.img
work=/root/nd1/qcom-msm89x7-nd1.img
cp "$src" "$work"
m=/mnt/nd1boot; mkdir -p $m
mount -o loop,offset=$((2048*512)),sizelimit=$((997376*512)) "$work" $m
cp /root/nd1/msm8937-nokia-nd1.dtb $m/
sed -i 's/^\(\s*append\) quiet splash plymouth.ignore-serial-consoles plymouth.prefer-fbcon /\1 console=tty0 PMOS_NOSPLASH lk2nd.pass-simplefb /' $m/extlinux/extlinux.conf
cat $m/extlinux/extlinux.conf; ls -l $m/msm8937-nokia-nd1.dtb $m/vmlinuz $m/initramfs
umount $m
cp "$work" /mnt/d/Nokia5-images/qcom-msm89x7-nd1.img
lk=/mnt/c/Users/Darhanelo/Desktop/Nokia5/lk2nd/lk2nd-msm8952.img
stat -c '%s %n' "$work" "$lk"; sha256sum "$work" "$lk"
