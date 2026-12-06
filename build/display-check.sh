#!/bin/sh
cd /sys/class/backlight/backlight
echo "brightness $(cat brightness)/$(cat max_brightness) power $(cat bl_power)"
echo $(( $(cat max_brightness) / 2 )) > brightness
echo 0 > /sys/class/graphics/fb0/blank
systemctl restart buffyboard; chvt 2; chvt 1; sleep 3
echo "buffyboard $(systemctl is-active buffyboard), brightness now $(cat actual_brightness)"
dmesg | grep -iE 'error|underrun|timeout|fail' | grep -iE 'msm|dsi|mdp|panel|wled|adreno' | tail -8
dmesg | grep -A1 'cut here' | tail -4
dmesg | grep -E 'WARNING:' | tail -4
cat /sys/kernel/debug/dri/1/state 2>/dev/null | grep -E 'active=|mode:' | head -6
echo "vblank/irq:"; grep -iE 'msm|mdss|mdp|dsi' /proc/interrupts | cut -c1-90
