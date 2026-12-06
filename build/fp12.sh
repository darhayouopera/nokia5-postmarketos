cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; P=/root/stockk/venv/bin/python
F="bl #0x40c2c|; '(\[%-20s\]|FingerGoodix)|ldr r[0-9], \[pc|add r[0-9], pc ; =0x8e1048"
echo "== gf_set_mode 34814"; $P -B ta.py dis 0x34814 0x16 | grep -vE "$F"
$P -B ta.py dis 0x346c4 0x160 | grep -E "bl |movw|b\.w|; '[a-z]" | grep -vE "$F"
echo "== callers of set_mode / write_word(0x834) / cfg download"; $P -B -c "
exec(open('ta.py').read().split('if __name__')[0])
for i,(a,s,m,o,r) in enumerate(ins):
    if m in ('bl','b.w') and o in ('#0x42cec','#0x34814'):
        print('%05x %s %s in %05x %s'%(a,m,o,func(a),names.get(func(a),'')), [x[3] for x in ins[i-4:i] if x[3].startswith('r1,')])
    if m=='movw' and o.endswith('#0x834'): print('movw834 %05x in %05x %s'%(a,func(a),names.get(func(a),'')))
"
