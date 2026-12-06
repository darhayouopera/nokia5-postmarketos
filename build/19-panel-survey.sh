#!/bin/bash
# Find the factory description of the Nokia 5 panel and the tool that turns it into a Linux driver.
d=/root/stockdt/stock-03.dts
grep -noE 'qcom,mdss_dsi_[a-z0-9_]*(nt35521|nd1)[a-z0-9_]*' $d | head
grep -nE 'qcom,mdss-dsi-panel-name = ".*(nt35521|NT35521|nt35521s)' $d | head
echo "--- reset / backlight / supplies of dsi ctrl"
grep -nE 'qcom,platform-(reset|enable|bklight)[a-z-]*gpio|qcom,mdss-dsi-bl-pmic-control-type|qcom,mdss-dsi-pan-enable' $d | head -20
cd /root/src
[ -d lmdpg ] || git clone -q https://github.com/msm8916-mainline/linux-mdss-dsi-panel-driver-generator.git lmdpg
git -C lmdpg log -1 --format="generator %h %cd"
ls linux/drivers/gpu/drm/panel/ | grep -iE 'nt35521|nokia' | head
grep -rln 'nt35521' linux/drivers/gpu/drm/panel/ | head
