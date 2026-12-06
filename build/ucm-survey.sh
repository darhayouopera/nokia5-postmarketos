#!/bin/sh
U=/usr/share/alsa/ucm2
cat $U/conf.d/motorola-hannah/motorola-hannah.conf
ls $U/conf.d/ | grep -E 'moto|xiaomi'
f=$(sed -n 's/.*File "\(.*\)".*/\1/p' $U/conf.d/motorola-hannah/motorola-hannah.conf | head -1); echo "== $U$f"; cat $U$f
grep -E 'Include|File' $U$f
ls $U/codecs/msm8916-wcd 2>/dev/null $U/codecs/msm8953-wcd 2>/dev/null; ls $U/codecs | grep -i -E 'wcd|msm|qcom'
for a in /sys/class/i2c-adapter/i2c-*; do echo "$(basename $a) $(readlink -f $a)"; done 2>/dev/null; ls -l /sys/bus/i2c/devices/ | awk '{print $9, $11}'
