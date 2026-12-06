import re
L = open('/root/stockdt/stock-03.dts').read()
m = re.search(r'pinctrl@1000000 \{.*?phandle = <(0x[0-9a-f]+)>', L, re.S)
T = '0xa7'
cand = list(range(0, 4)) + list(range(85, 89)) + list(range(96, 100))
lines = L.split('\n')
for g in cand:
    hits = []
    for i, l in enumerate(lines):
        if re.search(r'<[^>]*\b%s 0x%02x\b' % (T, g), l) and 'gpio' in l: hits.append(l.strip()[:90])
        elif re.search(r'"gpio%d(\0|")' % g, l) and 'pins' in l:
            name = next((lines[j].strip() for j in range(i, i - 8, -1) if lines[j].strip().endswith('{') and 'mux' not in lines[j] and 'config' not in lines[j]), '')
            fn = next((x.strip() for x in lines[i:i + 3] if 'function' in x), '')
            hits.append('%s %s %s' % (name, l.strip()[:60], fn))
    print(g, hits[:5])
