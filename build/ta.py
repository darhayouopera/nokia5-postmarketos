#!/usr/bin/env python3
"""Thumb-2 helper for the Goodix TA: find code referencing strings, disassemble ranges with annotations.
usage: ta.py xref <regex> | ta.py dis <hexaddr> [len]"""
import re, struct, sys, bisect, pickle, os
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
f = open('/root/gx/goodixfp.elf', 'rb').read()
TEXT = f[0x3000:0x3000 + 0x8939e]
DOFF, DVA, DSZ = 0x8c3a0, 0x8a000, 0x156674
def rd(va, n):
    if va < len(TEXT): return TEXT[va:va + n]
    if DVA <= va < DVA + DSZ: return f[DOFF + va - DVA:DOFF + va - DVA + n]
    if 0x8e1000 <= va < 0x8e1210: return f[0x1e2f00 + va - 0x8e1000:][:n]
    return b''
def cstr(va):
    s = rd(va, 100).split(b'\0')[0]
    return s.decode() if len(s) >= 4 and all(32 <= c < 127 or c in (9, 10, 13) for c in s) else None
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.skipdata = True
def scan():
    """linear sweep; resolve ldr-literal+add pc, adr and movw/movt"""
    cache = '/root/gx/scan.pkl'
    if os.path.exists(cache): return pickle.load(open(cache, 'rb'))
    ins, refs, reg = [], {}, {}
    for a, sz, m, o in md.disasm_lite(TEXT, 0):
        ref = None
        p = [x.strip() for x in o.split(',')]
        mm = re.match(r'(\w+), \[pc, #(-?0x[0-9a-f]+|-?\d+)\]', o)
        if m.startswith('ldr') and mm:
            t = ((a + 4) & ~3) + int(mm.group(2), 0)
            if 0 <= t < len(TEXT) - 4: reg[mm.group(1)] = ('lit', struct.unpack_from('<I', TEXT, t)[0])
        elif m == 'add' and len(p) == 2 and p[1] == 'pc' and p[0] in reg:
            ref = (reg[p[0]][1] + a + 4) & 0xffffffff; reg.pop(p[0])
        elif m.startswith('adr') and len(p) == 2 and p[1].startswith('#'): ref = ((a + 4) & ~3) + int(p[1][1:], 0)
        elif m == 'movw': reg[p[0]] = ('w', int(p[1][1:], 0))
        elif m == 'movt' and p[0] in reg and reg[p[0]][0] == 'w': reg[p[0]] = ('lit', int(p[1][1:], 0) << 16 | reg[p[0]][1])
        ins.append((a, sz, m, o, ref))
    pickle.dump(ins, open(cache, 'wb'))
    return ins
ins = scan(); addrs = [i[0] for i in ins]
funcs = [a for a, s, m, o, r in ins if m.startswith('push') and 'lr' in o]
def func(a): return funcs[bisect.bisect_right(funcs, a) - 1]
names = {}
for a, s, m, o, r in ins:
    if r is not None:
        c = cstr(r)
        if c and re.fullmatch(r'[A-Za-z_]\w*(gf|GF|Gf)\w*|(gf|GF|milan|Milan|fp|FP)_?\w+', c): names.setdefault(func(a), c)
def show(start, n):
    i = bisect.bisect_left(addrs, start)
    while i < len(ins) and ins[i][0] < start + n:
        a, s, m, o, r = ins[i]; e = ''
        if r is not None: e = ' ; ' + (repr(cstr(r)) if cstr(r) else '=0x%x %s' % (r, rd(r, 12).hex(' ')))
        if m in ('bl', 'blx', 'b.w') and o.startswith('#'):
            t = int(o[1:], 0); e = ' ; ' + names.get(t, '')
        print('%05x %s %s%s' % (a, m, o, e)); i += 1
if __name__ == '__main__':
    if sys.argv[1] == 'xref':
        for a, s, m, o, r in ins:
            if r is not None and cstr(r) and re.search(sys.argv[2], cstr(r)):
                print('%05x in %05x %s | %r' % (a, func(a), names.get(func(a), ''), cstr(r)))
    else:
        show(int(sys.argv[2], 16), int(sys.argv[3], 0) if len(sys.argv) > 3 else 400)
