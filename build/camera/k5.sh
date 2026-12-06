cd /root/src/linux/drivers/media/i2c
sed -n '/^static int imx258_power_on/,/^static int imx258_start\|^static int imx258_enum/p' imx258.c | head -70
sed -n '/^static int imx258_probe/,/imx258_identify_module/p' imx258.c
grep -n "link_freq_menu\|636\|633\|IMX258_LINK_FREQ\|\.width = \|\.height = \|lanes\|cci_\|MEDIA_BUS_FMT_S" imx258.c | head -50
