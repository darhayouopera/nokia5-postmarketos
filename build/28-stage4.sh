#!/bin/bash
# Stage 4 dtb: fuel gauge, audio DSP + internal codec, and the spare i2c buses (to locate the speaker amp).
set -e
B=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build
D=/root/src/linux/arch/arm64/boot/dts/qcom
grep -nE '^\s*(blsp[12]_i2c[0-9]): ' $D/msm8937.dtsi
python3 - <<'EOF'
p = '/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/make-nd1-dts.py'
t = open(p).read()
if '&pmi8950_fg {' not in t:
    def once(old, new):
        global t
        assert t.count(old) == 1, old
        t = t.replace(old, new)
    once('#include "pm8937.dtsi"', '#include "pm8937.dtsi"\n#include "msm8937-qdsp6.dtsi"')
    once('&pm8937_resin {', """&adsp {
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

&blsp2_i2c2 {
	status = "okay";
};

&pm8937_resin {""")
    once('Not yet: audio, modem.', 'Stage 4: fuel gauge, audio DSP, internal codec.\nNot yet: speaker amplifier, modem.')
    open(p, 'w').write(t)
EOF
python3 $B/make-nd1-dts.py
cd /root/nd1
cp $B/msm8937-nokia-nd1.dtb msm8937-nokia-nd1.stage3.dtb
cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp -I /root/src/linux/include -I /root/src/linux/scripts/dtc/include-prefixes -I $D \
    $D/msm8937-nokia-nd1.dts > nd1.pp.dts
dtc -I dts -O dtb -@ -o msm8937-nokia-nd1.dtb nd1.pp.dts 2> dtc.log || { cat dtc.log; exit 1; }
cp msm8937-nokia-nd1.dtb $B/
echo built
