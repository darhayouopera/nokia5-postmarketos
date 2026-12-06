#!/usr/bin/env python3
"""Disassemble stock-kernel functions with strings and data references annotated. Usage: st4.py func..."""
import re, struct, subprocess, sys
E = '/root/stockk/vmlinux.elf'
raw = open('/root/stockk/Image-boot-full', 'rb').read()
BASE = 0xffffffc000080000
nm = subprocess.check_output(['aarch64-linux-gnu-nm', '-n', E], text=True).splitlines()
syms = [(int(a, 16), n) for a, t, n in (l.split() for l in nm if len(l.split()) == 3)]
byname = {}
for a, n in syms: byname.setdefault(n, a)
byaddr = {}
for a, n in syms: byaddr.setdefault(a, n)
if sys.argv[1] == '-l':
    for a, n in syms:
        if re.search(sys.argv[2], n, re.I): print(hex(a), n)
    sys.exit()
def end_of(a): return min(x for x, _ in syms if x > a)
def note(v):
    if v in byaddr: return byaddr[v]
    o = v - BASE
    if 0 <= o < len(raw):
        s = raw[o:o + 90].split(b'\0')[0]
        if len(s) > 2 and all(32 <= c < 127 or c in (9, 10, 1) for c in s): return repr(s.decode('latin1'))
        return 'data %s' % raw[o:o + 16].hex(' ')
    return 'bss+0x%x' % o
for f in sys.argv[1:]:
    a = byname[f]
    out = subprocess.check_output(['aarch64-linux-gnu-objdump', '-d', '--no-show-raw-insn', '--start-address=%#x' % a, '--stop-address=%#x' % end_of(a), E], text=True)
    print('=====', f)
    page = {}
    for l in out.splitlines():
        m = re.match(r'\s*([0-9a-f]+):\s+(\S+)\s*(.*)', l)
        if not m: continue
        addr, op, args = m.groups(); extra = ''
        args = args.split('//')[0].strip()
        r = args.split(',')[0]
        if op == 'adrp': page[r] = int(args.split(',')[1].split()[0], 16)
        else:
            p = [x.strip() for x in args.split(',')]
            if op == 'add' and len(p) == 3 and p[1] in page and p[2].startswith('#'):
                v = page[p[1]] + int(p[2][1:], 0); extra = ' ; ' + note(v); page[r] = v
            elif op.startswith(('ldr', 'str')):
                mm = re.search(r'\[(x\d+),\s*#(\d+)\]', args)
                if mm and mm.group(1) in page: extra = ' ; @' + note(page[mm.group(1)] + int(mm.group(2)))
        args = re.sub(r'[0-9a-f]{16} <([^>]+)>', r'\1', args)
        print(addr[-6:], op, args + extra)
