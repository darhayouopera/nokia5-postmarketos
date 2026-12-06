#!/bin/sh
modprobe i2c-dev
n=$(for a in /sys/bus/i2c/devices/i2c-*; do case "$(readlink -f $a)" in *i2c-amp*) basename $a | cut -d- -f2;; esac; done | head -1)
echo "amp bus: $n"; [ -n "$n" ] || { cat /sys/kernel/debug/devices_deferred; exit 0; }
timeout 30 i2cdetect -y -r $n
for a in 0x34 0x35 0x36 0x37; do
  if v=$(timeout 3 i2cget -y $n $a 0x03 w 2>/dev/null); then echo "$a revision reg raw=$v"
    for r in 0x00 0x04 0x08 0x09 0x46; do echo "  reg $r = $(i2cget -y $n $a $r w)"; done
  fi
done
