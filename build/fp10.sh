cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
$P -B -c "
exec(open('ta.py').read().split('def scan')[0])
t=0x42c6a
for m,o in enumerate(rd(t,0x15)):
    a=t+2*o
    # name string loaded at target
    ins=list(md.disasm_lite(TEXT[a:a+6],a))
    import struct
    reg={}
    lit=((a+4)&~3)+int(ins[0][3].split('#')[1].rstrip(']'),0); v=struct.unpack_from('<I',TEXT,lit)[0]
    print(m, cstr((v+ins[1][0]+4)&0xffffffff))
"
$P -B ta.py xref '(?i)(set_?mode|setMode|image mode|capture|mode *=|download_?c(on)?f)' | head -60
