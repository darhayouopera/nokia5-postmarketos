#!/usr/bin/env python3
"""Stage 7 (vibrator, flashlight) or, with argument 'modem', stage 8 (modem processor) in the dts generator."""
import sys
p = '/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/make-nd1-dts.py'
t = open(p).read()
def add(marker, block):
    global t
    if marker in t: return print('already', marker)
    assert t.count('&pm8937_resin {') == 1
    t = t.replace('&pm8937_resin {', block + '&pm8937_resin {')
    print('added', marker)
if 'modem' in sys.argv[1:]:
    add('&bam_dmux {', """&mba_mem {
	status = "okay";
};

&modem {
	mss-supply = <&pm8937_s1>;
	pll-supply = <&pm8937_l7>;
	status = "okay";
};

&bam_dmux {
	status = "okay";
};

&bam_dmux_dma {
	status = "okay";
};

""")
else:
    add('&pmi8950_haptics {', """/* values from the stock qpnp-haptic and qpnp-flash-led nodes */
&pmi8950_haptics {
	qcom,actuator-type = <HAP_TYPE_ERM>;
	qcom,brake-pattern = <0x3 0x3 0x0 0x0>;
	qcom,wave-play-rate-us = <5263>;
	qcom,wave-shape = <HAP_WAVE_SQUARE>;
	qcom,vmax-millivolt = <3300>;
	status = "okay";
};

&pmi8950_flash {
	#address-cells = <1>;
	#size-cells = <0>;
	status = "okay";

	led@0 {
		reg = <0>;
		function = LED_FUNCTION_FLASH;
		color = <LED_COLOR_ID_WHITE>;
		led-max-microamp = <200000>;
		flash-max-microamp = <1000000>;
		flash-max-timeout-us = <1280000>;
	};
};

""")
    if 'qcom,spmi-haptics.h' not in t:
        t = t.replace('#include <dt-bindings/interrupt-controller/irq.h>', '#include <dt-bindings/interrupt-controller/irq.h>\n#include <dt-bindings/input/qcom,spmi-haptics.h>\n#include <dt-bindings/leds/common.h>')
open(p, 'w').write(t)
