#!/bin/bash
# Stage 2a: add the WCNSS (Wi-Fi/Bluetooth) core to the nd1 device tree and rebuild the dtb.
set -e
B=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build
python3 - <<'EOF'
p='/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/make-nd1-dts.py'
t=open(p).read()
if '&wcnss {' not in t:
    add = """&wcnss {
	vddpx-supply = <&pm8937_l5>;
	status = "okay";
};

&wcnss_ctrl {
	firmware-name = "wlan/prima/WCNSS_qcom_wlan_nv.bin";
};

/* supply voltages match the stock pronto node: 1.8 V xo, 1.3 V rfa, 3.3 V pa, 1.8 V dig */
&wcnss_iris {
	compatible = "qcom,wcn3660b";
	vddxo-supply = <&pm8937_l7>;
	vddrfa-supply = <&pm8937_l19>;
	vddpa-supply = <&pm8937_l9>;
	vdddig-supply = <&pm8937_l5>;
};

&wcnss_mem {
	status = "okay";
};

&xo_board {"""
    assert t.count('&xo_board {') == 1
    t = t.replace('&xo_board {', add)
    t = t.replace('Not yet: panel driver, GPU, touchscreen, Wi-Fi/BT, audio, modem.',
                  'Stage 2a: Wi-Fi/BT (WCNSS).\nNot yet: panel driver, GPU, touchscreen, audio, modem.')
    open(p,'w').write(t)
EOF
python3 $B/make-nd1-dts.py
cd /root/nd1
cp msm8937-nokia-nd1.dtb msm8937-nokia-nd1.stage1.dtb
cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp \
    -I /root/src/linux/include -I /root/src/linux/scripts/dtc/include-prefixes -I /root/src/linux/arch/arm64/boot/dts/qcom \
    /root/src/linux/arch/arm64/boot/dts/qcom/msm8937-nokia-nd1.dts > nd1.pp.dts
dtc -I dts -O dtb -@ -o msm8937-nokia-nd1.dtb nd1.pp.dts 2> dtc.log || { cat dtc.log; exit 1; }
cp msm8937-nokia-nd1.dtb $B/msm8937-nokia-nd1.dtb
cp msm8937-nokia-nd1.stage1.dtb $B/
fdtget msm8937-nokia-nd1.dtb /soc@0/remoteproc@a204000 status 2>/dev/null || dtc -qq -I dtb -O dts msm8937-nokia-nd1.dtb | grep -B3 -A3 'qcom,wcn3660b'
ls -l msm8937-nokia-nd1*.dtb
