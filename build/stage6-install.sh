#!/bin/sh
set -e
U=/usr/share/alsa/ucm2
cp /root/nd1-boot-backup/HiFi.noSpeaker.conf $U/Nokia/nd1/HiFi.conf
# keep a copy of everything hand-made outside packages
mkdir -p /root/nd1-boot-backup/handmade && cp -r $U/Nokia $U/conf.d/nokia-nd1 /root/nd1-boot-backup/handmade/
cp /tmp/msm8937-nokia-nd1.dtb /boot/dtbs/qcom/msm8937-nokia-nd1.dtb
cp /tmp/msm8937-nokia-nd1.dtb /boot/msm8937-nokia-nd1.dtb
cp /boot/initramfs /root/nd1-boot-backup/initramfs.before-stage6
mkinitfs > /tmp/mkinitfs.log 2>&1 || { tail -20 /tmp/mkinitfs.log; cp /root/nd1-boot-backup/initramfs.before-stage6 /boot/initramfs; exit 1; }
cmp /boot/msm8937-nokia-nd1.dtb /tmp/msm8937-nokia-nd1.dtb && echo DTB-OK
grep -q lk2nd.pass-simplefb /boot/extlinux/extlinux.conf && grep -q pmos_root_uuid /boot/extlinux/extlinux.conf && echo BOOT-OK
sync
