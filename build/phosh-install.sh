#!/bin/sh
mkdir -p /root/nd1-boot-backup/pre-phosh && cp /boot/extlinux/extlinux.conf /boot/initramfs /boot/msm8937-nokia-nd1.dtb /root/nd1-boot-backup/pre-phosh/
apk add postmarketos-ui-phosh
rc=$?
echo "APK-RC=$rc"
echo "--- boot check"
cat /boot/extlinux/extlinux.conf
cmp /boot/msm8937-nokia-nd1.dtb /root/nd1-boot-backup/pre-phosh/msm8937-nokia-nd1.dtb && echo DTB-SAME
grep -q lk2nd.pass-simplefb /boot/extlinux/extlinux.conf && grep -q pmos_root_uuid /boot/extlinux/extlinux.conf && echo BOOT-OK
sync
echo FINISHED
