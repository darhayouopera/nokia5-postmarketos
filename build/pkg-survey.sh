#!/bin/sh
k=$(uname -r)
o=/root/nd1-boot-backup/orig-modules/q6afe.ko.zst
if [ -f $o ]; then mv $o /lib/modules/$k/kernel/sound/soc/qcom/qdsp6/ && depmod $k; fi
echo "q6afe -> $(modinfo -n q6afe)"
ls /lib/modules/$k/updates/ /usr/share/alsa/ucm2/Nokia/nd1 /usr/share/alsa/ucm2/conf.d/nokia-nd1
for f in /etc/kernel-cmdline.d/*nd1* /etc/kernel-cmdline.d/*plymouth* /etc/modules-load.d/*nd1* /etc/modprobe.d/*nd1* /etc/NetworkManager/conf.d/*nd1* /etc/dconf/db/local.d/*nd1* /etc/systemd/system/*nd1*; do [ -e "$f" ] && { echo "== $f"; cat "$f"; }; done
ls -l /etc/apk/keys/; apk info -W /etc/kernel-cmdline.d/20-plymouth.conf 2>&1 | tail -1
cat /sys/kernel/random/boot_id
