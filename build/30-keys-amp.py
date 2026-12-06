#!/usr/bin/env python3
"""Touch driver: report the capacitive keys (and log raw key bytes). Dtb: bit-banged i2c to the speaker amp."""
p = '/root/nd1/nvt/novatek-nvt-ts.c'
t = open(p).read()
def once(old, new):
    global t
    assert t.count(old) == 1, old
    t = t.replace(old, new)
if 'NVT_TS_KEY_BYTES' not in t:
    once('#define NVT_TS_MAX_TOUCHES		10\n', '''#define NVT_TS_MAX_TOUCHES		10
/* two bytes after the touch records: 0xf8 marker and a key bitmap */
#define NVT_TS_KEY_BYTES		2
#define NVT_TS_KEY_MARKER		0xf8
''')
    once('u8 buf[NVT_TS_TOUCH_SIZE * NVT_TS_MAX_TOUCHES];', '''u8 buf[NVT_TS_TOUCH_SIZE * NVT_TS_MAX_TOUCHES + NVT_TS_KEY_BYTES];
	u8 last_key[NVT_TS_KEY_BYTES];''')
    once('static irqreturn_t nvt_ts_irq(int irq, void *dev_id)', '''static const unsigned int nvt_ts_keys[] = { KEY_BACK, KEY_HOMEPAGE, KEY_APPSELECT };

static irqreturn_t nvt_ts_irq(int irq, void *dev_id)''')
    once('''				 data->max_touches * NVT_TS_TOUCH_SIZE);
	if (error)
		return IRQ_HANDLED;
''', '''				 data->max_touches * NVT_TS_TOUCH_SIZE + NVT_TS_KEY_BYTES);
	if (error)
		return IRQ_HANDLED;

	touch = &data->buf[data->max_touches * NVT_TS_TOUCH_SIZE];
	if (memcmp(touch, data->last_key, NVT_TS_KEY_BYTES)) {
		memcpy(data->last_key, touch, NVT_TS_KEY_BYTES);
		dev_dbg(dev, "key bytes %*ph\\n", NVT_TS_KEY_BYTES, touch);
	}
	for (i = 0; i < ARRAY_SIZE(nvt_ts_keys); i++)
		input_report_key(data->input, nvt_ts_keys[i],
				 touch[0] == NVT_TS_KEY_MARKER && (touch[1] & BIT(i)));
''')
    once('''	if (data->buf[NVT_TS_PARAMS_MAX_BUTTONS])
		dev_warn(dev, "Touchscreen buttons are not supported\\n");
''', '''	dev_info(dev, "parameters: %*ph\\n", NVT_TS_PARAMS_SIZE, data->buf);
''')
    once('	touchscreen_parse_properties(input, true, &data->prop);\n', '''	touchscreen_parse_properties(input, true, &data->prop);
	for (int k = 0; k < ARRAY_SIZE(nvt_ts_keys); k++)
		input_set_capability(input, EV_KEY, nvt_ts_keys[k]);
''')
    open(p, 'w').write(t)
    print('driver patched')

p = '/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/make-nd1-dts.py'
t = open(p).read()
if 'i2c-amp' not in t:
    once('&pm8937_resin {', """/* the stock system drives the TFA9891 speaker amp over gpio22 (sda) / gpio23 (scl) */
&{/} {
	i2c-amp {
		compatible = "i2c-gpio";
		sda-gpios = <&tlmm 22 (GPIO_ACTIVE_HIGH | GPIO_OPEN_DRAIN)>;
		scl-gpios = <&tlmm 23 (GPIO_ACTIVE_HIGH | GPIO_OPEN_DRAIN)>;
		i2c-gpio,delay-us = <3>;
		#address-cells = <1>;
		#size-cells = <0>;
	};
};

&pm8937_resin {""")
    open(p, 'w').write(t)
    print('dts patched')
