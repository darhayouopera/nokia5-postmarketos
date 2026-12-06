#!/usr/bin/env python3
"""Print the stock touch supply nodes and the mainline driver's chip table and probe checks."""
import re
t = open('/root/stockdt/stock-03.dts').read().split('\n')
for name in ('regulator_tp_iovdd', 'regulator_tp_avdd'):
    for i, l in enumerate(t):
        if re.match(r'\s*' + name + r'[@\w]* \{', l):
            for x in t[i:i+14]:
                print(x.strip())
                if x.strip() == '};': break
d = open('/root/src/linux/drivers/input/touchscreen/novatek-nvt-ts.c').read().split('\n')
print('\n'.join(d[20:50])); print('.....'); print('\n'.join(d[243:322]))
