#!/bin/sh
# Install the local support package; reboot only if the boot files are sane afterwards.
set -e
a=/tmp/nokia-nd1-support-1-r1.apk
apk add --no-network --allow-untrusted --simulate $a > /tmp/sim.log 2>&1 || { cat /tmp/sim.log; exit 1; }
cat /tmp/sim.log
if grep -E 'Purging|Downgrading|Upgrading' /tmp/sim.log | grep -vq 'Upgrading nokia-nd1-support '; then echo "simulation wants other changes - stopping"; exit 1; fi
b=/root/nd1-boot-backup/pre-package; mkdir -p $b
cp /boot/initramfs /boot/extlinux/extlinux.conf /boot/dtbs/qcom/msm8937-nokia-nd1.dtb $b/
apk add --no-network --allow-untrusted $a 2>&1 | tail -15
apk info -e nokia-nd1-support
grep -q 'lk2nd.pass-simplefb' /boot/extlinux/extlinux.conf && grep -q pmos_root_uuid /boot/extlinux/extlinux.conf
cmp /boot/dtbs/qcom/msm8937-nokia-nd1.dtb $b/msm8937-nokia-nd1.dtb
test -s /boot/initramfs
sync; echo BOOT-OK
systemd-run --quiet --on-active=2 systemctl reboot
