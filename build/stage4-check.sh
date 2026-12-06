#!/bin/sh
echo "--- battery"; ls /sys/class/power_supply; for p in /sys/class/power_supply/*bms* /sys/class/power_supply/*fg* /sys/class/power_supply/*attery*; do [ -f $p/uevent ] && cat $p/uevent | grep -E 'NAME|CAPACITY|STATUS|VOLTAGE_NOW|CURRENT_NOW|TEMP'; done
upower -i /org/freedesktop/UPower/devices/DisplayDevice 2>/dev/null | grep -E 'percentage|state'
echo "--- dsp"; for r in /sys/class/remoteproc/*; do echo "$(cat $r/name) $(cat $r/state)"; done
echo "--- sound"; cat /proc/asound/cards; aplay -l 2>/dev/null | grep ^card
dmesg | grep -iE 'adsp|q6|apr|wcd|asoc|sound|pmi.*fg|fuel' | grep -iE 'error|fail|defer|up\b|ready' | tail -12
echo "--- i2c"; modprobe i2c-dev; for a in /sys/class/i2c-adapter/i2c-*; do echo "$(basename $a) $(readlink -f $a/device | grep -oE '[0-9a-f]+\.i2c')"; done
for n in $(i2cdetect -l | awk '{print $1}' | sed 's/i2c-//'); do echo "bus $n:"; timeout 20 i2cdetect -y -r $n 2>&1 | tail -n +2; done
