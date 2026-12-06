#!/bin/sh
findmnt -rno TARGET,SOURCE | grep -iE 'firmware|persist|modem'
find /lib/firmware /usr/lib/firmware /run/msm-firmware-loader /var/lib/msm-firmware-loader -iname '*adsp*' -o -iname 'mba.*' -o -iname 'modem.mdt' 2>/dev/null | head -20
cat /sys/class/remoteproc/*/name /sys/class/remoteproc/*/state | tr '\n' ' '; echo
cat /sys/class/power_supply/qcom-smbchg-usb/uevent
ls /usr/share/alsa/ucm2/ /usr/share/alsa/ucm2/conf.d 2>/dev/null | head -40
apk info -L soc-qcom-msm89x7-ucm | grep -iE 'motorola|cedric|xiaomi' | head
systemctl status rmtfs --no-pager | tail -4 | cut -c1-150
