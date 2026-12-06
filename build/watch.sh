#!/bin/sh
# 20-minute recorder for the hands-on test: touch + keys, backlight, USB state, battery.
d=/var/log/nd1-watch; mkdir -p $d; rm -f $d/*
ev() { grep -A5 "Name=\"$1\"" /proc/bus/input/devices | grep -o 'event[0-9]*' | head -1; }
for n in nd1-nvt-ts pm8941_pwrkey pm8941_resin gpio-keys; do timeout 1200 cat /dev/input/$(ev $n) > $d/$n.bin & done
dmesg -n 1
i=0
while [ $i -lt 1200 ]; do
  echo "$(date +%T) bl=$(cat /sys/class/backlight/backlight/actual_brightness) pw=$(cat /sys/class/backlight/backlight/bl_power) usb=$(cat /sys/class/udc/ci_hdrc.0/state | tr ' ' '_') bat=$(cat /sys/class/power_supply/qcom-battery/capacity) jack=$(amixer -c 0 cget name='Headphone Jack' 2>/dev/null | grep -o 'values=o[nf]*')" >> $d/state.log
  sleep 1; i=$((i+1))
done
wait
