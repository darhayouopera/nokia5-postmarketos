#!/bin/sh
uptime
apk info -e nokia-nd1-support; apk info -W /usr/lib/modules/7.1.3-msm89x7/updates/q6afe.ko
head -1 /proc/asound/cards
echo "q6afe loaded=$(cat /sys/module/q6afe/srcversion) updates=$(modinfo -F srcversion /usr/lib/modules/7.1.3-msm89x7/updates/q6afe.ko)"
lsmod | grep -E 'nvt|nd1|tfa' | awk '{print $1}' | tr '\n' ' '; echo
cat /sys/class/graphics/fb0/name /sys/class/power_supply/qcom-battery/capacity
alsaucm -c nokia-nd1 set _verb HiFi set _enadev Speaker >/dev/null && timeout 15 aplay -q -D hw:0,0 -c 1 -r 48000 -f S16_LE -d 1 /dev/zero && echo "speaker path: PLAYS"
systemctl --failed --no-legend | awk '{print $2}'
systemctl is-active greetd NetworkManager
