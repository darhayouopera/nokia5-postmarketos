#!/bin/sh
# Read-only (apart from refreshing the package index): how /boot gets regenerated and what installing a keyboard would change.
apk update -q 2>&1 | tail -3
echo "--- simulate"; apk add --simulate buffyboard 2>&1 | tail -20
echo "--- upgradable"; apk version -l '<' 2>/dev/null | head -20
echo "--- deviceinfo"; grep -E 'cmdline|dtb|extlinux' /usr/share/deviceinfo/deviceinfo /usr/share/deviceinfo/device-qcom-msm89x7
echo "--- readers"; grep -rn 'etc/deviceinfo' /usr/share/boot-deploy /usr/bin/boot-deploy /usr/share/postmarketos-mkinitfs /usr/share/misc/source_deviceinfo /usr/share/postmarketos-installkernel 2>/dev/null | head
which boot-deploy mkinitfs
echo "--- extlinux generator"; grep -n -A45 '^create_extlinux_config' /usr/share/boot-deploy/boot-deploy-functions.sh | head -90
grep -n 'dtb' /usr/share/boot-deploy/boot-deploy-functions.sh | head -40
ls /boot/dtbs/qcom | grep -E 'nokia'; ls /etc/boot /etc/kernel-cmdline* /usr/lib/kernel-cmdline* /etc/kernel-cmdline.d /usr/share/kernel-cmdline.d 2>/dev/null
