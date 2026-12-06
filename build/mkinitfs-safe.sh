#!/bin/sh
# Rebuild the initramfs after replacing modules; keep the previous one and restore it on failure.
set -e
mkdir -p /root/nd1-boot-backup
cp /boot/initramfs /root/nd1-boot-backup/initramfs.last-good
if ! mkinitfs >/tmp/mkinitfs.log 2>&1; then cp /root/nd1-boot-backup/initramfs.last-good /boot/initramfs; echo "mkinitfs FAILED"; tail -5 /tmp/mkinitfs.log; exit 1; fi
grep -q 'lk2nd.pass-simplefb' /boot/extlinux/extlinux.conf && grep -q pmos_root_uuid /boot/extlinux/extlinux.conf || { echo "extlinux.conf check failed"; exit 1; }
sync; echo INITFS-OK
systemd-run --quiet --on-active=2 systemctl reboot   # a plain background job dies with the ssh session
