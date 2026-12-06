#!/bin/sh
# Make the nd1 dtb and kernel command line survive /boot regeneration, then regenerate and verify.
set -e
mkdir -p /root/nd1-boot-backup && cp /boot/extlinux/extlinux.conf /boot/initramfs /boot/msm8937-nokia-nd1.dtb /root/nd1-boot-backup/
cp /boot/msm8937-nokia-nd1.dtb /boot/dtbs/qcom/msm8937-nokia-nd1.dtb
rm -f /boot/msm8937-nokia-nd1.dtb.prev
mkdir -p /etc/kernel-cmdline.d
printf '# Nokia 5: keep the text console visible and let lk2nd hand over its framebuffer\nconsole=tty0 PMOS_NOSPLASH lk2nd.pass-simplefb\n' > /etc/kernel-cmdline.d/90-nokia-nd1.conf
printf '# no splash on this console-only phone\n' > /etc/kernel-cmdline.d/20-plymouth.conf
echo "cmdline: $(generate-kernel-cmdline)"
mkinitfs > /tmp/mkinitfs.log 2>&1 || { tail -20 /tmp/mkinitfs.log; cp /root/nd1-boot-backup/extlinux.conf /boot/extlinux/; cp /root/nd1-boot-backup/initramfs /root/nd1-boot-backup/msm8937-nokia-nd1.dtb /boot/; exit 1; }
grep -iE 'error|warn' /tmp/mkinitfs.log | head -5 || true
cat /boot/extlinux/extlinux.conf
ls -l /boot/vmlinuz /boot/initramfs /boot/msm8937-nokia-nd1.dtb
cmp /boot/msm8937-nokia-nd1.dtb /root/nd1-boot-backup/msm8937-nokia-nd1.dtb && echo DTB-SAME
grep -q lk2nd.pass-simplefb /boot/extlinux/extlinux.conf && grep -q pmos_root_uuid /boot/extlinux/extlinux.conf && grep -q 'fdtdir /' /boot/extlinux/extlinux.conf && echo BOOT-OK
sync
