mount -o ro,loop,noload /mnt/d/Nokia5-backup-20261204/system.img /mnt/stocksys || exit 1
cd /mnt/stocksys/system/vendor
echo "== all sensor libs (base names)"; ls lib/libmmcamera_*.so | sed 's|lib/libmmcamera_||; s|\.so$||' | grep -E "^(s5k|imx|ov|hi[0-9]|gc|sp|mt9)" | grep -vE "eeprom" | tr '\n' ' '; echo
echo "== FIH / nd1 specific"; ls etc/camera | grep -iE "nd1|fih|config" | head; grep -hE "SensorName|EepromName|<Position>|LaneMask|ModesSupported" etc/camera/camera_config.xml | head -40
ls lib | grep -iE "nd1|fih" | head
cd /; umount /mnt/stocksys
awk '/qcom,camera@[0-3] \{/{p=1} p{print} p&&/^\t+\};/{p=0}' /root/stockdt/stock-03.dts | grep -E "camera@|csiphy|csid|position|reg =|gpio-reset|gpio-standby|gpios =|clock-rates|mount-angle|eeprom-src|actuator|cam-vreg-min" | head -50
