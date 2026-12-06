#!/bin/sh
# Install release 4 (cameras, PIN on the login screen) and check the boot files.
set -e
a=/tmp/nokia-nd1-support-1-r4.apk
apk add --no-network --allow-untrusted --simulate $a > /tmp/sim.log 2>&1 || { cat /tmp/sim.log; exit 1; }
cat /tmp/sim.log
if grep -E 'Purging|Downgrading|Upgrading' /tmp/sim.log | grep -v 'nokia-nd1-support'; then echo "simulation wants other changes - stopping"; exit 1; fi
b=/root/nd1-boot-backup/pre-package-r4; mkdir -p $b
cp /boot/initramfs /boot/extlinux/extlinux.conf /boot/dtbs/qcom/msm8937-nokia-nd1.dtb $b/
apk add --no-network --allow-untrusted $a 2>&1 | tail -15
mkdir -p /root/nd1-apk; cp $a /root/nd1-apk/
grep -q 'lk2nd.pass-simplefb' /boot/extlinux/extlinux.conf && grep -q pmos_root_uuid /boot/extlinux/extlinux.conf
cmp /boot/dtbs/qcom/msm8937-nokia-nd1.dtb $b/msm8937-nokia-nd1.dtb
test -s /boot/initramfs
sync; echo BOOT-OK
echo "apk-new files: $(find /etc /usr/lib/systemd -name '*.apk-new' | tr '\n' ' ')"
modprobe --show-depends nd1_imx258 | awk -F/ '{print $NF}' | tr '\n' ' '; echo
systemctl daemon-reload
systemctl is-enabled nokia-nd1-camera; systemctl is-active nokia-nd1-keys nd1-pin.socket | tr '\n' ' '; echo
