// SPDX-License-Identifier: GPL-2.0
/*
 * Applies the camera overlay while loaded.  First the analog supply of the rear sensor (pm8937 l22),
 * which the device tree fixes at 3.3 V, is retuned to the 2.8 V the stock firmware uses.  If it does
 * not read 2.8 V afterwards, no camera is added.
 */
#include <linux/module.h>
#include <linux/of.h>
#include <linux/of_platform.h>
#include <linux/platform_device.h>
#include <linux/regulator/consumer.h>
#include <linux/regulator/driver.h>
#include <linux/regulator/machine.h>
#include "internal.h"
#include "ov.h"

#define ND1_AVDD_UV 2800000

static int guard_id, cam_id;
static struct regulator *avdd;

static int nd1_retune(void)
{
	struct platform_device *pdev;
	struct regulation_constraints *c;
	struct device_node *np;
	int ret, uv;

	np = of_find_node_by_path("/nd1-l22-guard");
	if (!np)
		return -ENODEV;
	pdev = of_find_device_by_node(np);
	of_node_put(np);
	if (!pdev)
		return -ENODEV;
	avdd = regulator_get(&pdev->dev, "vana");
	put_device(&pdev->dev);
	if (IS_ERR(avdd))
		return PTR_ERR(avdd);
	if (strcmp(avdd->rdev->desc->name, "l22") && !strstr(avdd->rdev->desc->name, "l22")) {
		pr_err("nd1_camov: got regulator %s instead of l22\n", avdd->rdev->desc->name);
		ret = -ENODEV;
		goto put;
	}
	if (regulator_is_enabled(avdd) && regulator_get_voltage(avdd) != ND1_AVDD_UV) {
		pr_err("nd1_camov: l22 is already on at another voltage\n");
		ret = -EBUSY;
		goto put;
	}
	c = avdd->rdev->constraints;
	c->min_uV = ND1_AVDD_UV;
	c->max_uV = ND1_AVDD_UV;
	c->valid_ops_mask |= REGULATOR_CHANGE_VOLTAGE;
	ret = regulator_set_voltage(avdd, ND1_AVDD_UV, ND1_AVDD_UV);
	uv = regulator_get_voltage(avdd);
	pr_info("nd1_camov: %s set to %d uV (ret %d)\n", avdd->rdev->desc->name, uv, ret);
	if (!ret && uv == ND1_AVDD_UV)
		return 0;
	ret = -EINVAL;
put:
	regulator_put(avdd);
	return ret;
}

static int __init nd1_camov_init(void)
{
	int ret;

	ret = of_overlay_fdt_apply(nd1_guard, sizeof(nd1_guard), &guard_id, NULL);
	if (ret)
		return ret;
	ret = nd1_retune();
	if (ret)
		goto drop_guard;
	ret = of_overlay_fdt_apply(nd1_cam, sizeof(nd1_cam), &cam_id, NULL);
	if (!ret)
		return 0;
	regulator_put(avdd);
drop_guard:
	of_overlay_remove(&guard_id);
	return ret;
}

static void __exit nd1_camov_exit(void)
{
	of_overlay_remove(&cam_id);
	regulator_put(avdd);
	of_overlay_remove(&guard_id);
}

module_init(nd1_camov_init);
module_exit(nd1_camov_exit);
MODULE_LICENSE("GPL");
