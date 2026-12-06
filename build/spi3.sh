cd /root/src/linux
echo "== clocks"; grep -nE "BLSP2_QUP3" include/dt-bindings/clock/qcom,gcc-msm8917.h; grep -c "blsp2_qup3_spi_apps_clk" drivers/clk/qcom/gcc-msm8917.c
echo "== spi irqs/dma"; sed -n 1805,1860p arch/arm64/boot/dts/qcom/msm8917.dtsi | grep -nE "interrupts|dmas|dma [0-9]|reg ="
grep -n "include" arch/arm64/boot/dts/qcom/msm8937.dtsi | head; grep -n "OF_OVERLAY\|of_overlay_fdt_apply" include/linux/of.h | head -3; grep -n "EXPORT_SYMBOL_GPL(of_overlay_fdt_apply" drivers/of/overlay.c
ls /root/nd1* /root/mods 2>/dev/null | head; ls -d /root/*/ 
