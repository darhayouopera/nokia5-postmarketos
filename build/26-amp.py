#!/usr/bin/env python3
"""List factory I2C devices, audio-related GPIO pinctrl states and speaker hints."""
import re
lines = open('/root/stockdt/stock-03.dts').read().split('\n')
stack = []
i2c = []
for i, l in enumerate(lines):
    s = l.strip()
    if s.endswith('{'):
        stack.append([s[:-1].strip(), None, None, i + 1])
    elif s == '};' and stack:
        n = stack.pop()
        if stack and re.match(r'i2c@', stack[-1][0]) and n[1]:
            i2c.append((stack[-1][0], n[0], n[1], n[2]))
    elif stack and s.startswith('compatible ='):
        stack[-1][1] = s.split('=', 1)[1].strip(' ;')
    elif stack and s.startswith('status ='):
        stack[-1][2] = s.split('=', 1)[1].strip(' ;')
for x in i2c:
    print(x)
for i, l in enumerate(lines):
    if re.search(r'(spk|speaker|ext[-_]pa|amp|us-euro|quat|hph)[\w-]*\s*\{', l, re.I) and 'camp' not in l:
        body = []
        d = 0
        for x in lines[i:i + 30]:
            if re.search(r'pins =|function =|label|gpio', x):
                body.append(x.strip())
            d += x.count('{') - x.count('}')
            if d <= 0:
                break
        print(i + 1, l.strip(), ' '.join(body)[:300])
