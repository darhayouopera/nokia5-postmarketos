#!/usr/bin/env python3
"""Print the stock i2c6 node and resolve the pins of its pinctrl states."""
import re
s = open('/root/stockdt/stock-03.dts').read()
lines = s.split('\n')
def block(i):
    d = 0; out = []
    for x in lines[i:]:
        out.append(x); d += x.count('{') - x.count('}')
        if d <= 0: return out
i = next(n for n, l in enumerate(lines) if l.strip().startswith('i2c@7af6000 {'))
b = block(i)
print('\n'.join(x.rstrip() for x in b[:60]))
for ph in re.findall(r'pinctrl-\d = <([^>]+)>', '\n'.join(b)):
    for h in ph.split():
        j = next((n for n, l in enumerate(lines) if re.search(r'phandle = <%s>;' % h, l)), None)
        if j is None: continue
        k = j
        while not lines[k].rstrip().endswith('{'): k -= 1
        # walk up to the node that owns this phandle
        depth = len(lines[j]) - len(lines[j].lstrip())
        while not (lines[k].rstrip().endswith('{') and len(lines[k]) - len(lines[k].lstrip()) < depth): k -= 1
        print('-- phandle', h, ' '.join(x.strip() for x in block(k) if re.search(r'pins =|function|\{', x))[:300])
