#!/bin/sh
# Read-only survey: firmware and calibration files needed by the WCNSS Wi-Fi/Bluetooth core.
echo "--- loader"; ls /run/msm-firmware-loader /run/msm-firmware-loader/mnt/* 2>/dev/null | head -60
find /run/msm-firmware-loader /lib/firmware -iname '*wcnss*' 2>/dev/null
find /run/msm-firmware-loader/mnt/persist -iname '*nv*' -o -iname '*wlan*' -o -iname '*mac*' 2>/dev/null
mkdir -p /tmp/sys && mount -o ro /dev/disk/by-partlabel/system /tmp/sys && {
  echo "--- stock system"; find /tmp/sys -iname '*WCNSS*' 2>/dev/null
  umount /tmp/sys; }
echo "--- dmesg"; dmesg | grep -iE 'wcn|remoteproc|firmware' | head -30
echo "--- tools"; which nmcli nmtui wpa_supplicant iwd rfkill; systemctl is-active NetworkManager
echo "--- boot"; ls -l /boot | grep -E 'nd1|extlinux|vmlinuz|initramfs'; df -h /boot | tail -1
