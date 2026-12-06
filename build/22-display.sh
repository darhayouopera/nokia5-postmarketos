#!/bin/bash
# Stage 3: panel driver (generated from the factory description), DSI, WLED backlight and Adreno 505.
set -e
B=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build
C=/root/.local/var/pmbootstrap/chroot_native
rm -rf $C/home/pmos/kb/panel && mkdir -p $C/home/pmos/kb/panel
src=$C/home/pmos/kb/panel/panel-nokia-nd1-nt35521s.c
cp /root/nd1/panel/mdss_dsi_nt35521s_720p_video/panel-mdss-dsi-nt35521s.c $src
sed -i 's#<linux/device-id/of.h>#<linux/mod_devicetable.h>#; s#"mdss,dsi-nt35521s" }, // FIXME#"nokia,nd1-nt35521s" },#; s#panel-mdss-dsi-nt35521s",#panel-nokia-nd1-nt35521s",#; s#// Copyright (c) 2026 FIXME#// Panel of the Nokia 5 (nd1)#' $src
[ -f /root/src/linux/include/linux/device-id/of.h ] && sed -i 's#<linux/mod_devicetable.h>#<linux/device-id/of.h>#' $src
echo 'obj-m := panel-nokia-nd1-nt35521s.o' > $C/home/pmos/kb/panel/Makefile
python3 -I $B/panel-api.py $src
cp $src $B/
cat > $C/home/pmos/kb/panel.sh <<'EOF'
set -e
cd /home/pmos/kb/linux
make ARCH=arm64 LLVM=1 LOCALVERSION= M=/home/pmos/kb/panel KBUILD_MODPOST_WARN=1 modules > ../panel.log 2>&1 || { tail -30 ../panel.log; exit 1; }
grep -E 'error|incompatible' ../panel.log | head || true
llvm-strip --strip-debug /home/pmos/kb/panel/panel-nokia-nd1-nt35521s.ko
strings /home/pmos/kb/panel/panel-nokia-nd1-nt35521s.ko | grep -E '^(vermagic|alias=of)'
EOF
python3 /root/pmbootstrap/pmbootstrap.py --as-root chroot -- sh /home/pmos/kb/panel.sh
cp $C/home/pmos/kb/panel/panel-nokia-nd1-nt35521s.ko $B/
python3 - <<'EOF'
p='/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/make-nd1-dts.py'
t=open(p).read()
if '&mdss_dsi0 {' not in t:
    def once(old, new):
        global t
        assert t.count(old) == 1, old
        t = t.replace(old, new)
    once('&pm8937_resin {', """&gpu {
	status = "okay";
};

&mdss {
	status = "okay";
};

&mdss_dsi0 {
	vdda-supply = <&pm8937_l2>;
	vddio-supply = <&pm8937_l6>;
	status = "okay";

	panel@0 {
		/* lk2nd replaces this with the compatible of the detected panel */
		compatible = "nokia,nd1-panel";
		reg = <0>;
		reset-gpios = <&tlmm 60 GPIO_ACTIVE_LOW>;
		backlight = <&pmi8950_wled>;
		pinctrl-0 = <&panel_default>;
		pinctrl-names = "default";

		port {
			panel_in: endpoint {
				remote-endpoint = <&mdss_dsi0_out>;
			};
		};
	};
};

&mdss_dsi0_out {
	data-lanes = <0 1 2>;
	remote-endpoint = <&panel_in>;
};

&mdss_dsi0_phy {
	vddio-supply = <&pm8937_l6>;
	status = "okay";
};

/* limits taken from the stock qpnp-wled node */
&pmi8950_wled {
	qcom,current-limit-microamp = <20000>;
	qcom,num-strings = <2>;
	qcom,ovp-millivolt = <29500>;
	qcom,external-pfet;
	status = "okay";
};

&pm8937_resin {""")
    once('\tsdc2_cd_default: sdc2-cd-default-state {', """	panel_default: panel-default-state {
		pins = "gpio60";
		function = "gpio";
		drive-strength = <8>;
		bias-disable;
		output-high;
	};

	sdc2_cd_default: sdc2-cd-default-state {""")
    once('Not yet: panel driver, GPU, audio, modem.', 'Stage 3: panel, backlight, GPU.\nNot yet: audio, modem.')
    open(p,'w').write(t)
EOF
python3 $B/make-nd1-dts.py
cd /root/nd1
cp $B/msm8937-nokia-nd1.dtb msm8937-nokia-nd1.stage2.dtb
cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp \
    -I /root/src/linux/include -I /root/src/linux/scripts/dtc/include-prefixes -I /root/src/linux/arch/arm64/boot/dts/qcom \
    /root/src/linux/arch/arm64/boot/dts/qcom/msm8937-nokia-nd1.dts > nd1.pp.dts
dtc -I dts -O dtb -@ -o msm8937-nokia-nd1.dtb nd1.pp.dts 2> dtc.log || { cat dtc.log; exit 1; }
cp msm8937-nokia-nd1.dtb $B/
