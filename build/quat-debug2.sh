#!/bin/sh
c=/sys/kernel/debug/dynamic_debug/control
for f in 'sound/soc/*' 'sound/core/*'; do echo "file $f +p" > $c 2>/dev/null; done
echo "dyndbg on: $(grep -c ' =p' $c) printk: $(cat /proc/sys/kernel/printk)"
amixer -q -c 0 cset name='PRI_MI2S_RX Audio Mixer MultiMedia1' 0; amixer -q -c 0 cset name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 1
echo "nd1-marker-start" > /dev/kmsg
timeout 30 aplay -D hw:0,0 -c 2 -r 48000 -f S16_LE -d 1 /dev/zero > /tmp/aplay.log 2>&1; echo "rc=$?"
cat /tmp/aplay.log | tail -3
ip route | head -2; cat /etc/resolv.conf | head -3
dmesg | sed -n '/nd1-marker-start/,$p' | grep -v 'Modules' | cut -c16-210 | head -60
amixer -q -c 0 cset name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 0
for f in 'sound/soc/*' 'sound/core/*'; do echo "file $f -p" > $c 2>/dev/null; done
