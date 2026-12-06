// SPDX-License-Identifier: GPL-2.0
/* Applies the nd1 SPI overlay at run time, so that nothing on /boot changes while the bus is untested. */
#include <linux/module.h>
#include <linux/of.h>
#include "ov.h"

static int ovcs_id;

static int __init nd1_spi7ov_init(void)
{
	return of_overlay_fdt_apply(nd1_spi7_dtbo, nd1_spi7_dtbo_len, &ovcs_id, NULL);
}

static void __exit nd1_spi7ov_exit(void)
{
	of_overlay_remove(&ovcs_id);
}

module_init(nd1_spi7ov_init);
module_exit(nd1_spi7ov_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Nokia 5 (nd1) SPI overlay for the Goodix sensor");
