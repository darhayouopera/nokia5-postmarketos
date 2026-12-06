import re
L = open('/root/stockdt/stock-03.dts').read().split('\n')
st = []; nodes = []
for l in L:
    s = l.strip()
    if s.endswith('{'): st.append({'name': s[:-1].strip(), 'p': {}, 'parent': st[-1] if st else None}); nodes.append(st[-1])
    elif s == '};' : st.pop() if st else None
    elif st and '=' in s: k, v = s.split('=', 1); st[-1]['p'][k.strip()] = v.strip(' ;')
for n in nodes:
    p = n['parent']
    if p and p['name'].startswith('i2c@') and 'compatible' in n['p'] and n['p'].get('status','') != '"disabled"':
        print(p['name'], n['name'], n['p']['compatible'], {k: v for k, v in n['p'].items() if 'gpio' in k or k == 'interrupts'})
