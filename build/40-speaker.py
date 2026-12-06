#!/usr/bin/env python3
"""TFA9891 support: patch a copy of tfa989x.c and wire the amp (quaternary MI2S on gpio 94/95/12/13) into the dts."""
import os
src = open('/root/src/linux/sound/soc/codecs/tfa989x.c').read()
def sub(t, old, new):
    assert t.count(old) == 1, old
    return t.replace(old, new)
src = sub(src, '#define TFA9890_REVISION		0x80\n', '#define TFA9890_REVISION		0x80\n#define TFA9891_REVISION		0x92\n')
src = sub(src, 'static const struct tfa989x_rev tfa9890_rev = {', '''/* register values of tfa9891_specific() in NXP's GPL-2.0 tfa98xx driver (version 18.0) */
static const struct reg_sequence tfa9891_reg_init[] = {
	{ TFA989X_SYS_CTRL, 0x025d },
	{ 0x10, 0x0018 },
	{ 0x22, 0x0003 },
	{ 0x25, 0x0001 },
	{ TFA989X_CURRENTSENSE1, 0x0000 },
	{ 0x55, 0x3ffb },
};

static int tfa9891_init(struct regmap *regmap)
{
	return regmap_multi_reg_write(regmap, tfa9891_reg_init,
				      ARRAY_SIZE(tfa9891_reg_init));
}

static const struct tfa989x_rev tfa9891_rev = {
	.rev	= TFA9891_REVISION,
	.init	= tfa9891_init,
};

static const struct tfa989x_rev tfa9890_rev = {''')
src = sub(src, '{ .compatible = "nxp,tfa9890", .data = &tfa9890_rev },', '{ .compatible = "nxp,tfa9890", .data = &tfa9890_rev },\n	{ .compatible = "nxp,tfa9891", .data = &tfa9891_rev },')
os.makedirs('/root/nd1/tfa', exist_ok=True)
open('/root/nd1/tfa/snd-soc-tfa989x.c', 'w').write(src)
open('/root/nd1/tfa/Makefile', 'w').write('obj-m := snd-soc-tfa989x.o\n')

p = '/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/make-nd1-dts.py'
t = open(p).read()
if 'nxp,tfa9891' not in t:
    t = sub(t, '		#address-cells = <1>;\n		#size-cells = <0>;\n	};\n};\n\n&pm8937_resin {', '''		#address-cells = <1>;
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
		qcom,sd-lines = <0>;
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

&pm8937_resin {''')
    t = sub(t, '	panel_default: panel-default-state {', '''	amp_i2s_default: amp-i2s-default-state {
		pins = "gpio12", "gpio13", "gpio94", "gpio95";
		function = "sec_mi2s";
		drive-strength = <8>;
		bias-disable;
	};

	panel_default: panel-default-state {''')
    open(p, 'w').write(t)
print('ok')
