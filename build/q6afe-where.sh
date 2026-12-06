#!/bin/sh
k=$(uname -r)
for f in $(find /lib/modules/$k -name 'q6afe.ko*'); do echo "$f $(modinfo -F srcversion $f) $(stat -c %s $f)"; done
echo "loaded $(cat /sys/module/q6afe/srcversion)  taint=[$(cat /sys/module/q6afe/taint)]"
grep -E 'q6afe\.ko' /lib/modules/$k/modules.dep | cut -d: -f1
ls /etc/depmod.d /lib/depmod.d 2>/dev/null; cat /etc/depmod.d/* /lib/depmod.d/* 2>/dev/null
dmesg | grep -iE 'q6afe|snd_q6|taint|disagrees|Unknown symbol' | grep -v 'Modules linked' | head -8 | cut -c1-180
zcat /boot/initramfs 2>/dev/null | strings | grep -m3 q6afe
