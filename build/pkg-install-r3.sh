#!/bin/sh
# Install release 3, check the boot files, then switch from the temporary service to the packaged one.
set -e
a=/tmp/nokia-nd1-support-1-r3.apk
apk add --no-network --allow-untrusted --simulate $a > /tmp/sim.log 2>&1 || { cat /tmp/sim.log; exit 1; }
cat /tmp/sim.log
if grep -E 'Purging|Downgrading|Upgrading' /tmp/sim.log | grep -v 'nokia-nd1-support'; then echo "simulation wants other changes - stopping"; exit 1; fi
b=/root/nd1-boot-backup/pre-package-r3; mkdir -p $b
cp /boot/initramfs /boot/extlinux/extlinux.conf /boot/dtbs/qcom/msm8937-nokia-nd1.dtb $b/
apk add --no-network --allow-untrusted $a 2>&1 | tail -15
mkdir -p /root/nd1-apk; cp $a /root/nd1-apk/
grep -q 'lk2nd.pass-simplefb' /boot/extlinux/extlinux.conf && grep -q pmos_root_uuid /boot/extlinux/extlinux.conf
cmp /boot/dtbs/qcom/msm8937-nokia-nd1.dtb $b/msm8937-nokia-nd1.dtb
test -s /boot/initramfs
sync; echo BOOT-OK
echo "apk-new files: $(find /etc /usr/lib/systemd -name '*.apk-new' | tr '\n' ' ')"
rm -rf /run/systemd/system/nokia-nd1-keys.service.d
systemctl daemon-reload
systemctl restart nokia-nd1-keys
systemctl restart nd1-pin.socket
sleep 18
systemctl is-active nokia-nd1-keys nd1-pin.socket
journalctl -u nokia-nd1-keys --since -20s -o cat --no-pager | grep -E "ready|fingerprint|rror|Trace|File|load"
tr '\0' ' ' < /proc/$(systemctl show -p MainPID --value nokia-nd1-keys)/cmdline; echo
busctl --system call net.reactivated.Fprint /net/reactivated/Fprint/Device/0 net.reactivated.Fprint.Device ListEnrolledFingers s user
nd1-pin status
