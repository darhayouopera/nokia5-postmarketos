cd /root/src/linux/arch/arm64/boot/dts/qcom
echo "== spi nodes in our SoC dtsi"; grep -nE "(blsp[12]_spi[0-9]|spi@[0-9a-f]+) ?[:{]" msm8917.dtsi msm8937.dtsi | head -20
echo "== pins 85-88"; grep -nE -B6 '"gpio8[5-8]"' msm8917.dtsi msm8937.dtsi | head -50
echo "== stock goodix / spi"; S=/root/stockdt/stock-03.dts; grep -nE "goodix|spi@[0-9a-f]+ \{|spi7|blsp.*spi" $S | head -30
n=$(grep -nE "spi@7af7000|spi@7af[0-9]000" $S | head -1 | cut -d: -f1); [ -n "$n" ] && sed -n "$n,$((n+45))p" $S
