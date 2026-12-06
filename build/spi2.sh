cd /root/src/linux/arch/arm64/boot/dts/qcom; S=/root/stockdt/stock-03.dts
sed -n 11965,12000p $S
echo "== stock spi/i2c hosts near blsp2"; grep -nE "^\s+(spi|i2c|serial)@7a[ef][0-9a-f]000 \{" $S
echo "== stock pinctrl using gpio85-88"; grep -nE -B3 -A3 '"gpio8[5-8]"' $S | head -60
echo "== our blsp2 / spi3 node"; sed -n 1972,2000p msm8937.dtsi; sed -n 2048,2070p msm8937.dtsi; grep -nE "(i2c|spi|uart)@7a[ef][0-9a-f]000" msm8937.dtsi msm8917.dtsi
echo "== pinmux driver groups for gpio85-88"; grep -nE "PINGROUP\((85|86|87|88)," /root/src/linux/drivers/pinctrl/qcom/pinctrl-msm8917.c /root/src/linux/drivers/pinctrl/qcom/pinctrl-msm8937.c 2>/dev/null
grep -n "blsp_spi" /root/src/linux/drivers/pinctrl/qcom/pinctrl-msm8917.c | head -30
