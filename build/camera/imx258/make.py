"""The kernel's own imx258 driver plus two things this board needs: the reset line (active low) and the
fourth supply (l17, focus motor / board rail).   python3 -I make.py imx258.c out.c"""
import sys
t = open(sys.argv[1], encoding='utf-8').read()

def edit(a, b):
    global t
    assert t.count(a) == 1, (a, t.count(a))
    t = t.replace(a, b)

edit('\t"vif",  /* IF (1.8V) supply */\n', '\t"vif",  /* IF (1.8V) supply */\n\t"vaf",  /* nd1: pm8937 l17 */\n')
edit('#define IMX258_NUM_SUPPLIES ARRAY_SIZE(imx258_supply_name)\n', '#define IMX258_NUM_SUPPLIES ARRAY_SIZE(imx258_supply_name)\n#include <linux/gpio/consumer.h>\n')
edit('\tstruct clk *clk;\n', '\tstruct clk *clk;\n\tstruct gpio_desc *reset;\n')
a = t.index('static int imx258_power_on(')
b = t.index('static int imx258_set_stream(')
body = t[a:b]
old_on = '\t\tregulator_bulk_disable(IMX258_NUM_SUPPLIES, imx258->supplies);\n\t}\n\n\treturn ret;'
assert body.count(old_on) == 1 and body.count('\tclk_disable_unprepare(imx258->clk);') == 1
body = body.replace(old_on, '\t\tregulator_bulk_disable(IMX258_NUM_SUPPLIES, imx258->supplies);\n\t\treturn ret;\n\t}\n\n\tusleep_range(1000, 2000);\n\tgpiod_set_value_cansleep(imx258->reset, 0);\n\tusleep_range(10000, 12000);\n\n\treturn ret;')
body = body.replace('\tclk_disable_unprepare(imx258->clk);', '\tgpiod_set_value_cansleep(imx258->reset, 1);\n\tclk_disable_unprepare(imx258->clk);')
t = t[:a] + body + t[b:]
edit('\tret = imx258_get_regulators(imx258);\n', '\timx258->reset = devm_gpiod_get_optional(imx258->dev, "reset", GPIOD_OUT_HIGH);\n\tif (IS_ERR(imx258->reset))\n\t\treturn dev_err_probe(imx258->dev, PTR_ERR(imx258->reset), "reset line\\n");\n\n\tret = imx258_get_regulators(imx258);\n')
open(sys.argv[2], 'w', encoding='utf-8', newline='\n').write(t)
