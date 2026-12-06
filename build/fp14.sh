cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
$P -B -c "
exec(open('ta.py').read().split('if __name__')[0])
f=func(0x32598); nxt=funcs[bisect.bisect_right(funcs,0x32598)]
print('func %x %s .. %x'%(f,names.get(f,''),nxt))
show(f,nxt-f)
for a,s,m,o,r in ins:
    if m in('bl','b.w') and o=='#0x%x'%f: print('caller %x in %x %s'%(a,func(a),names.get(func(a),'')))
" | grep -vE "bl #0x40c2c|; '(\[%-20s\]|FingerGoodix)|=0x8e1048"
echo "== strings about cfg/dac/otp"; $P -B ta.py xref '(?i)(dac|tcode|fdt|update.*cfg|cfg.*(update|modify)|diff)' | head -50
