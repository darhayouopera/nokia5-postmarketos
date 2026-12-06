#!/bin/sh
# Hold the kernel (our modules and dtb match it), add i2c-tools, install the stage 4 dtb.
set -e
v=$(apk list -I 'linux-postmarketos-qcom-msm89x7' 2>/dev/null | awk '{print $1}' | sed 's/^linux-postmarketos-qcom-msm89x7-//' | head -1)
apk add -q "linux-postmarketos-qcom-msm89x7=$v" i2c-tools alsa-utils
grep -E 'linux-postmarketos' /etc/apk/world
cmp /boot/msm8937-nokia-nd1.dtb /tmp/msm8937-nokia-nd1.dtb || cp /boot/msm8937-nokia-nd1.dtb /root/nd1-boot-backup/msm8937-nokia-nd1.stage3.dtb
cp /tmp/msm8937-nokia-nd1.dtb /boot/dtbs/qcom/msm8937-nokia-nd1.dtb
cp /tmp/msm8937-nokia-nd1.dtb /boot/msm8937-nokia-nd1.dtb
grep -q lk2nd.pass-simplefb /boot/extlinux/extlinux.conf && echo BOOT-OK
sync
