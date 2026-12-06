#!/bin/sh
# One suspend-to-idle cycle with an RTC alarm; records what survived.
log=/var/log/nd1-sleep.log
{
echo "== $(date) mem_sleep: $(cat /sys/power/mem_sleep) wakealarm file: $(ls /sys/class/rtc/rtc0/wakealarm 2>/dev/null)"
dmesg -C
s=$(date +%s)
rtcwake -m ${1:-freeze} -s ${2:-20}
rc=$?
echo "rtcwake rc=$rc slept $(( $(date +%s) - s ))s"
sleep 25
echo "backlight $(cat /sys/class/backlight/backlight/actual_brightness) power $(cat /sys/class/backlight/backlight/bl_power)"
for r in /sys/class/remoteproc/*; do echo "$(cat $r/name) $(cat $r/state)"; done
echo "usb $(cat /sys/class/udc/ci_hdrc.0/state)  wifi $(ip -4 -br addr show wlan0)"
head -1 /proc/asound/cards; cat /sys/class/power_supply/qcom-battery/capacity
dmesg | grep -iE 'suspend|resume|wake|error|fail|timeout' | tail -20 | cut -c1-170
echo END
} > $log 2>&1
