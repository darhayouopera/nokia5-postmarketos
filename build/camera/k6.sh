cd /root/src/linux/drivers/media/i2c
sed -n 466,482p imx258.c; sed -n 484,492p imx258.c; sed -n 520,534p imx258.c; sed -n '/^struct imx258 {/,/^};/p' imx258.c; sed -n '/^static int imx258_get_regulators/,/^}/p' imx258.c; sed -n '/^static u32 imx258_get_format_code/,/^}/p' imx258.c
