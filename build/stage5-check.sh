#!/bin/sh
dmesg | grep -iE 'nvt-ts.*(param|button|key)' | head -4
grep -A4 'nd1-nvt-ts' /proc/bus/input/devices | grep -E 'Name|KEY'
modprobe i2c-dev
n=$(for a in /sys/bus/i2c/devices/i2c-*; do readlink -f $a | grep -q i2c-amp && basename $a | cut -d- -f2; done | head -1)
echo "amp bus: $n"; [ -n "$n" ] && timeout 30 i2cdetect -y -r $n
if [ -n "$n" ]; then for a in 0x34 0x35 0x36 0x37; do v=$(timeout 3 i2cget -y $n $a 0x03 w 2>/dev/null) && echo "$a rev(swapped)=$v"; done; fi
cat /sys/class/power_supply/qcom-battery/capacity; cat /proc/asound/cards | head -1
sshd -T 2>/dev/null | grep ^passwordauthentication
