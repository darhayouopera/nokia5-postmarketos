#!/usr/bin/env python3
"""Generate a first-stage mainline device tree for the Nokia 5 (nd1).

Base: msm8937-motorola-cedric.dts (same MSM8937 + PM8937 + PMI8950 design).
Board data: stock "FIH D1 DVT" device tree from this phone's recovery partition.
Stage 1 scope: eMMC, SD card, USB gadget, volume keys, bootloader framebuffer.
Stage 2a: Wi-Fi/BT (WCNSS).
Stage 2b: touchscreen.
Stage 3: panel, backlight, GPU.
Stage 4: fuel gauge, audio DSP, internal codec.
Not yet: loudspeaker (TFA9891 amp), modem, fingerprint.
"""
import re, pathlib
Q = pathlib.Path('/root/src/linux/arch/arm64/boot/dts/qcom')
src = (Q / 'msm8937-motorola-cedric.dts').read_text()

def block(text, header):
    """Return the complete node starting at the line that matches `header`."""
    m = re.search(header, text, re.M)
    i, depth = m.start(), 0
    for j in range(text.index('{', i), len(text)):
        depth += {'{': 1, '}': -1}.get(text[j], 0)
        if depth == 0:
            return text[i:text.index(';', j) + 1]

regulators = block(src, r'^&rpm_requests \{')
spmi = block(src, r'^&pm8937_spmi_regulators \{')

dts = '''// SPDX-License-Identifier: BSD-3-Clause

/dts-v1/;

#include <dt-bindings/arm/qcom,ids.h>
#include <dt-bindings/gpio/gpio.h>
#include <dt-bindings/interrupt-controller/irq.h>
#include <dt-bindings/input/qcom,spmi-haptics.h>
#include <dt-bindings/leds/common.h>
#include "msm8937.dtsi"
#include "pmi8950.dtsi"
#include "pm8937.dtsi"
#include "msm8937-qdsp6.dtsi"

/ {
	model = "Nokia 5 (nd1)";
	compatible = "nokia,nd1", "qcom,msm8937";
	qcom,msm-id = <QCOM_ID_MSM8937 0x2000>;
	qcom,board-id = <0x94 0>;
	chassis-type = "handset";

	aliases {
		mmc0 = &sdhc_1;
		mmc1 = &sdhc_2;
	};

	battery: battery {
		compatible = "simple-battery";
		charge-full-design-microamp-hours = <2900000>;
		constant-charge-current-max-microamp = <1000000>;
		voltage-min-design-microvolt = <3400000>;
		voltage-max-design-microvolt = <4400000>;
	};

	chosen {
		#address-cells = <2>;
		#size-cells = <2>;
		ranges;
		stdout-path = "framebuffer0";

		/* address, size and format are filled in by lk2nd (lk2nd.pass-simplefb) */
		framebuffer0: framebuffer@90001000 {
			compatible = "simple-framebuffer";
			reg = <0x0 0x90001000 0x0 (720 * 1280 * 3)>;
			width = <720>;
			height = <1280>;
			stride = <(720 * 3)>;
			format = "r8g8b8";
			clocks = <&gcc GCC_MDSS_AHB_CLK>,
				 <&gcc GCC_MDSS_AXI_CLK>,
				 <&gcc GCC_MDSS_VSYNC_CLK>,
				 <&gcc GCC_MDSS_MDP_CLK>,
				 <&gcc GCC_MDSS_BYTE0_CLK>,
				 <&gcc GCC_MDSS_PCLK0_CLK>,
				 <&gcc GCC_MDSS_ESC0_CLK>;
			power-domains = <&gcc MDSS_GDSC>;
			status = "disabled";
		};
	};

	gpio-keys {
		compatible = "gpio-keys";
		pinctrl-0 = <&gpio_keys_default>;
		pinctrl-names = "default";

		key-voldown {
			label = "Volume Down";
			linux,code = <KEY_VOLUMEDOWN>;
			gpios = <&tlmm 91 GPIO_ACTIVE_LOW>;
			debounce-interval = <15>;
		};
	};

	reserved-memory {
		/* regions the Nokia firmware keeps for itself */
		fih@c3200000 {
			reg = <0x0 0xc3200000 0x0 0x900000>;
			no-map;
		};

		pstore@c3b00000 {
			reg = <0x0 0xc3b00000 0x0 0x100000>;
			no-map;
		};

		tzapp@c3c00000 {
			reg = <0x0 0xc3c00000 0x0 0x1e00000>;
			no-map;
		};
	};

	tp_iovdd: regulator-tp-iovdd {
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

	vph_pwr: vph-pwr-regulator {
		compatible = "regulator-fixed";
		regulator-name = "vph_pwr";
		regulator-min-microvolt = <3700000>;
		regulator-max-microvolt = <3700000>;
		regulator-always-on;
		regulator-boot-on;
	};
};

/* stock reserves 0x5000000 for the modem; keep it untouched even with the modem off */
&mpss_mem {
	reg = <0x0 0x86800000 0x0 0x5000000>;
	status = "okay";
};

&blsp1_i2c3 {
	status = "okay";

	touchscreen@1 {
		compatible = "nokia,nd1-nvt-ts";
		reg = <0x01>;
		interrupt-parent = <&tlmm>;
		interrupts = <65 IRQ_TYPE_EDGE_FALLING>;
		reset-gpios = <&tlmm 64 GPIO_ACTIVE_LOW>;
		vcc-supply = <&tp_avdd>;
		iovcc-supply = <&tp_iovdd>;
		pinctrl-0 = <&tsp_default>;
		pinctrl-names = "default";
	};
};

&gpu {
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
		/* stock panel: fih,mdss_dsi_nt35521s_720p_video */
		compatible = "nokia,nd1-nt35521s";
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

&adsp {
	status = "okay";
};

&adsp_mem {
	status = "okay";
};

&apr {
	status = "okay";
};

&lpass_codec {
	status = "okay";
};

&wcd_codec {
	qcom,hphl-jack-type-normally-open;
	qcom,mbhc-vthreshold-high = <75 150 225 450 500>;
	qcom,mbhc-vthreshold-low = <75 150 225 450 500>;

	vdd-cdc-io-supply = <&pm8937_l5>;
	vdd-cdc-tx-rx-cx-supply = <&pm8937_s4>;
	vdd-micbias-supply = <&pm8937_l13>;
	status = "okay";
};

&sound {
	model = "nokia-nd1";

	audio-routing =
		"AMIC1", "MIC BIAS External1",
		"AMIC2", "MIC BIAS Internal2",
		"AMIC3", "MIC BIAS External1",
		"MM_DL1", "MultiMedia1 Playback",
		"MM_DL3", "MultiMedia3 Playback",
		"MM_DL4", "MultiMedia4 Playback",
		"MultiMedia2 Capture", "MM_UL2";

	status = "okay";
};

&pmi8950_fg {
	monitored-battery = <&battery>;
	power-supplies = <&pmi8950_smbcharger>;
	status = "okay";
};

/* enabled to locate the TFA9891 speaker amplifier (stock userspace: address 0x35) */
&blsp1_i2c2 {
	status = "okay";
};

&blsp2_i2c1 {
	status = "okay";
};

/* values from the stock qpnp-haptic and qpnp-flash-led nodes */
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

&mba_mem {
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

&{/} {
	i2c-amp {
		compatible = "i2c-gpio";
		sda-gpios = <&tlmm 22 (GPIO_ACTIVE_HIGH | GPIO_OPEN_DRAIN)>;
		scl-gpios = <&tlmm 23 (GPIO_ACTIVE_HIGH | GPIO_OPEN_DRAIN)>;
		i2c-gpio,delay-us = <3>;
		#address-cells = <1>;
		#size-cells = <0>;

		speaker_amp: audio-amplifier@35 {
			compatible = "nxp,tfa9891";
			reg = <0x35>;
			vddd-supply = <&pm8937_l5>;
			sound-name-prefix = "Speaker Amp";
			#sound-dai-cells = <0>;
		};
	};
};

/* the loudspeaker amp hangs off the quaternary MI2S, which uses the sec_mi2s pins */
&q6afedai {
	dai@22 {
		reg = <QUATERNARY_MI2S_RX>;
		qcom,sd-lines = <1>; /* stock: quat rx-lines 0x02 */
	};
};

&sound {
	pinctrl-0 = <&cdc_pdm_lines_default &amp_i2s_default>;
	pinctrl-1 = <&cdc_pdm_lines_sleep &amp_i2s_default>;

	quaternary-mi2s-dai-link {
		link-name = "Quaternary MI2S";
		cpu {
			sound-dai = <&q6afedai QUATERNARY_MI2S_RX>;
		};

		platform {
			sound-dai = <&q6routing>;
		};

		codec {
			sound-dai = <&speaker_amp>;
		};
	};
};

&pm8937_resin {
	linux,code = <KEY_VOLUMEUP>;
	status = "okay";
};

''' + spmi + '''

&pmi8950_smbcharger {
	monitored-battery = <&battery>;
	status = "okay";
};

''' + regulators + '''

&sdhc_1 {
	status = "okay";
};

&sdhc_2 {
	pinctrl-0 = <&sdc2_default &sdc2_cd_default>;
	pinctrl-1 = <&sdc2_default &sdc2_cd_default>;
	pinctrl-names = "default", "sleep";
	cd-gpios = <&tlmm 67 GPIO_ACTIVE_LOW>;
	status = "okay";
};

&sleep_clk {
	clock-frequency = <32768>;
};

&tlmm {
	/* gpio22/23 are the stock i2c6 bus; only 20/21 stay reserved */
	gpio-reserved-ranges = <20 2>;

	gpio_keys_default: gpio-keys-default-state {
		pins = "gpio91";
		function = "gpio";
		drive-strength = <2>;
		bias-pull-up;
	};

	tsp_default: tsp-default-state {
		pins = "gpio64", "gpio65";
		function = "gpio";
		drive-strength = <8>;
		bias-pull-up;
	};

	amp_i2s_default: amp-i2s-default-state {
		pins = "gpio12", "gpio13", "gpio94", "gpio95";
		function = "sec_mi2s";
		drive-strength = <8>;
		bias-disable;
	};

	panel_default: panel-default-state {
		pins = "gpio60";
		function = "gpio";
		drive-strength = <8>;
		bias-disable;
		output-high;
	};

	sdc2_cd_default: sdc2-cd-default-state {
		pins = "gpio67";
		function = "gpio";
		drive-strength = <2>;
		bias-pull-up;
	};
};

&usb {
	dr_mode = "peripheral";
	extcon = <&pmi8950_smbcharger>;
	status = "okay";
};

&usb_hs_phy {
	vdd-supply = <&pm8937_l2>;
	vdda1p8-supply = <&pm8937_l7>;
	vdda3p3-supply = <&pm8937_l13>;
	status = "okay";
};

&wcnss {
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

&xo_board {
	clock-frequency = <19200000>;
};
'''
(Q / 'msm8937-nokia-nd1.dts').write_text(dts)
pathlib.Path('/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/msm8937-nokia-nd1.dts').write_text(dts)
print('written', len(dts.splitlines()), 'lines')
