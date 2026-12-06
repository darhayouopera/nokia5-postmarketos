#!/usr/bin/env python3
"""Free gpio22/23 (stock HLOS bus i2c6, used for the TFA9891) and bit-bang it. gpio20/21 stay reserved."""
p = '/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/make-nd1-dts.py'
t = open(p).read()
assert t.count('gpio-reserved-ranges = <20 4>;') == 1
t = t.replace('gpio-reserved-ranges = <20 4>;', '/* gpio22/23 are the stock i2c6 bus; only 20/21 stay reserved */\n\tgpio-reserved-ranges = <20 2>;')
if 'i2c-amp' not in t:
    assert t.count('&pm8937_resin {') == 1
    t = t.replace('&pm8937_resin {', """&{/} {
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
