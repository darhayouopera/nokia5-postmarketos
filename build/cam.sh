cd /root/src/linux; git log -1 --oneline
echo "== camss compat in our kernel"; grep -o '"qcom,[a-z0-9]*-camss"' drivers/media/platform/qcom/camss/camss.c
grep -n "camss\|camera@\|cci@" arch/arm64/boot/dts/qcom/msm8937.dtsi arch/arm64/boot/dts/qcom/msm89[13]7*.dtsi 2>/dev/null | head
echo "== sensor drivers present"; ls drivers/media/i2c/ | grep -E "^(s5k|imx|ov|hi8|gc)" | tr '\n' ' '; echo
echo "== stock camera nodes"; grep -nE "qcom,camera@|qcom,eeprom@|sensor-position-(roll|pitch)|qcom,sensor-position|cam_vana|qcom,csiphy-sd-index|qcom,gpio-reset" /root/stockdt/stock-03.dts | head -30
mount -o ro,loop,noload /mnt/d/Nokia5-backup-20261204/system.img /mnt/stocksys && { echo "== stock sensor libs"; ls /mnt/stocksys/system/vendor/lib/ | grep -E "^libmmcamera_(s5k|imx|ov|hi[0-9]|gc|sp)" | head -20; ls /mnt/stocksys/system/vendor/etc/camera/ 2>/dev/null | grep -E "camera_config|s5k|imx|ov|hi" | head; cat /mnt/stocksys/system/vendor/etc/camera/msm8937_camera.xml 2>/dev/null | grep -E "SensorName|Position|LaneMask|SlaveAddr" | head -20; umount /mnt/stocksys; }
