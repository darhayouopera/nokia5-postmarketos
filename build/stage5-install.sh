#!/bin/sh
# New touch module (with key logging) + dtb with the amp bus; SSH becomes key-only so a short screen PIN is safe.
set -e
k=$(uname -r)
cp /lib/modules/$k/updates/novatek-nvt-ts.ko /root/nd1-boot-backup/novatek-nvt-ts.prev.ko
cp /tmp/novatek-nvt-ts.ko /lib/modules/$k/updates/
depmod $k
echo 'options novatek-nvt-ts dyndbg=+p' > /etc/modprobe.d/nd1-touch-debug.conf
cp /tmp/msm8937-nokia-nd1.dtb /boot/dtbs/qcom/msm8937-nokia-nd1.dtb
cp /tmp/msm8937-nokia-nd1.dtb /boot/msm8937-nokia-nd1.dtb
test -s /home/user/.ssh/authorized_keys
mkdir -p /etc/ssh/sshd_config.d
printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\n' > /etc/ssh/sshd_config.d/10-nokia-nd1.conf
sshd -t
sshd -T | grep -E '^(passwordauthentication|kbdinteractiveauthentication)'
sync
