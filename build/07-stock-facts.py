#!/usr/bin/env python3
"""Print the parts of the stock FIH D1 device tree that a mainline port needs."""
import re
t = open('/root/stockdt/stock-03.dts').read().split('\n')

def block(i, limit=45):
    depth, out = 0, []
    for l in t[i:]:
        out.append(l.replace('\t', ' ')); depth += l.count('{') - l.count('}')
        if depth <= 0: break
    return out[:limit]

def show(rx, count=1, limit=45):
    n = 0
    for i, l in enumerate(t):
        if re.search(rx, l) and l.rstrip().endswith('{'):
            print('\n'.join(block(i, limit))); n += 1
            if n >= count: break

print('##### reserved memory'); show(r'^\treserved-memory \{', 1, 130)
print('##### sdhci'); show(r'sdhci@7824900', 1, 40); show(r'sdhci@7864900', 1, 40)
print('##### keys'); show(r'gpio_keys \{', 1, 40)
print('##### touch');
for i, l in enumerate(t):
    if 'novatek,NVT-ts' in l:
        s = i
        while not t[s].rstrip().endswith('{'): s -= 1
        print('\n'.join(block(s))); break
print('##### splash'); show(r'splash_region', 2, 8)
