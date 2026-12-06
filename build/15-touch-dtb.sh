#!/bin/bash
# Stage 2b: Novatek touchscreen (stock: i2c3 @0x62, reset gpio64, irq gpio65, supplies switched by gpio46/47).
set -e
B=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build
python3 - <<'EOF'
p='/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/make-nd1-dts.py'
t=open(p).read()
if 'touchscreen@' not in t:
    def once(old, new):
        global t
        assert t.count(old) == 1, old
        t = t.replace(old, new)
    once('#include <dt-bindings/gpio/gpio.h>\n#include "msm8937.dtsi"',
         '#include <dt-bindings/gpio/gpio.h>\n#include <dt-bindings/interrupt-controller/irq.h>\n#include "msm8937.dtsi"')
    once('\tvph_pwr: vph-pwr-regulator {', """	tp_iovdd: regulator-tp-iovdd {
		compatible = "regulator-fixed";
		regulator-name = "tp_iovdd";
		regulator-min-microvolt = <1800000>;
		regulator-max-microvolt = <1800000>;
		gpio = <&tlmm 46 GPIO_ACTIVE_HIGH>;
		enable-active-high;
		startup-delay-us = <100>;
	};

	tp_avdd: regulator-tp-avdd {
		compatible = "regulator-fixed";
		regulator-name = "tp_avdd";
		regulator-min-microvolt = <2800000>;
		regulator-max-microvolt = <2800000>;
		gpio = <&tlmm 47 GPIO_ACTIVE_HIGH>;
		enable-active-high;
		startup-delay-us = <100>;
	};

	vph_pwr: vph-pwr-regulator {""")
    once('&pm8937_resin {', """&blsp1_i2c3 {
	status = "okay";

	touchscreen@62 {
		compatible = "novatek,nt11205-ts";
		reg = <0x62>;
		interrupt-parent = <&tlmm>;
		interrupts = <65 IRQ_TYPE_EDGE_FALLING>;
		reset-gpios = <&tlmm 64 GPIO_ACTIVE_LOW>;
		vcc-supply = <&tp_avdd>;
		iovcc-supply = <&tp_iovdd>;
		pinctrl-0 = <&tsp_default>;
		pinctrl-names = "default";
	};
};

&pm8937_resin {""")
    once('\tsdc2_cd_default: sdc2-cd-default-state {', """	tsp_default: tsp-default-state {
		pins = "gpio64", "gpio65";
		function = "gpio";
		drive-strength = <8>;
		bias-pull-up;
	};

	sdc2_cd_default: sdc2-cd-default-state {""")
    once('Not yet: panel driver, GPU, touchscreen, audio, modem.', 'Stage 2b: touchscreen.\nNot yet: panel driver, GPU, audio, modem.')
    open(p,'w').write(t)
EOF
python3 $B/make-nd1-dts.py
cd /root/nd1
cp msm8937-nokia-nd1.dtb msm8937-nokia-nd1.stage2a.dtb
cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp \
    -I /root/src/linux/include -I /root/src/linux/scripts/dtc/include-prefixes -I /root/src/linux/arch/arm64/boot/dts/qcom \
    /root/src/linux/arch/arm64/boot/dts/qcom/msm8937-nokia-nd1.dts > nd1.pp.dts
dtc -I dts -O dtb -@ -o msm8937-nokia-nd1.dtb nd1.pp.dts 2> dtc.log || { cat dtc.log; exit 1; }
cp msm8937-nokia-nd1.dtb $B/
ls -l msm8937-nokia-nd1.dtb
