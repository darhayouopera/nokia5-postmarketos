#!/bin/bash
# lk2nd detects "fih,mdss_dsi_nt35521s_720p_video" but only knows the qcom, prefix: name the panel directly.
set -e
B=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build
sed -i 's#/\* lk2nd replaces this with the compatible of the detected panel \*/#/* stock panel: fih,mdss_dsi_nt35521s_720p_video */#; s#compatible = "nokia,nd1-panel";#compatible = "nokia,nd1-nt35521s";#' $B/make-nd1-dts.py
python3 $B/make-nd1-dts.py
cd /root/nd1
cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp -I /root/src/linux/include -I /root/src/linux/scripts/dtc/include-prefixes -I /root/src/linux/arch/arm64/boot/dts/qcom \
    /root/src/linux/arch/arm64/boot/dts/qcom/msm8937-nokia-nd1.dts > nd1.pp.dts
dtc -I dts -O dtb -@ -o msm8937-nokia-nd1.dtb nd1.pp.dts 2> dtc.log || { cat dtc.log; exit 1; }
cp msm8937-nokia-nd1.dtb $B/
grep -c 'nokia,nd1-nt35521s' nd1.pp.dts
