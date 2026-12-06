import re, subprocess, struct
raw = open('/root/stockk/Image-boot-full', 'rb').read(); B = 0xffffffc000080000
out = subprocess.check_output(['python3', 'st4.py', 'gf_probe'], text=True)
body = out[:out.index('gf_probe+0x1d0\n8a8620') if False else out.index('input_register_device')]
r = {}
a = subprocess.check_output(['aarch64-linux-gnu-objdump', '-d', '--no-show-raw-insn', '--start-address=0xffffffc0008a8434', '--stop-address=0xffffffc0008a8620', '/root/stockk/vmlinux.elf'], text=True)
for l in a.splitlines():
    m = re.match(r'\s*[0-9a-f]+:\s+(\S+)\s+(.*)', l)
    if not m: continue
    op, ar = m.groups(); p = [x.strip() for x in ar.split('//')[0].split(',')]
    if op == 'adrp': r[p[0]] = int(p[1].split()[0], 16)
    elif op == 'add' and len(p) == 3 and p[1] in r and p[2].startswith('#'): r[p[0]] = r[p[1]] + int(p[2].split()[0][1:], 0)
    if op == 'ldrh' and '#16' in ar: break
start, end = r['x23'], r['x21']
print(hex(start), hex(end))
for o in range(start - B, end - B, 16):
    print(struct.unpack('<H', raw[o:o+2])[0], raw[o:o+16].hex(' '))
