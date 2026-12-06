# read-only camera survey
k=$(uname -r)
zcat /proc/config.gz 2>/dev/null | grep -E "VIDEO_QCOM_CAMSS|I2C_QCOM_CCI|VIDEO_S5K|VIDEO_AK7375|VIDEO_AK7345|VIDEO_DW9714|MSM_CAMCC|MSM_GCC_8917|MSM_GCC_8937|VIDEO_OV|VIDEO_IMX" | grep -v "is not set" | head -30
echo "-- sensor modules"; ls /lib/modules/$k/kernel/drivers/media/i2c/ | grep -E "^(s5k|ak7|dw9|ov|imx)" | tr '\n' ' '; echo
echo "-- camera nodes in the running device tree"; cd /proc/device-tree; for n in $(find . -type d \( -name '*camss*' -o -name '*cci*' -o -name 'camera*' \) 2>/dev/null | head -20); do echo "$n status=$(tr -d '\0' < $n/status 2>/dev/null) compat=$(tr '\0' ' ' < $n/compatible 2>/dev/null)"; done
ls /dev/video* /dev/media* 2>/dev/null; apk list -I 2>/dev/null | grep -E "^(libcamera|snapshot|megapixels|millipixels)[-0-9]" | cut -d' ' -f1
