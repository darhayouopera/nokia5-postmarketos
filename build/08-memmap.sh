#!/bin/bash
cd /root/src/linux/arch/arm64/boot/dts/qcom
python3 - <<'EOF'
t=open('msm8937.dtsi').read(); i=t.index('reserved-memory {'); d=0
for j in range(i,len(t)):
    if t[j]=='{': d+=1
    elif t[j]=='}':
        d-=1
        if d==0: break
print(t[i:j+1])
EOF
echo "--- lk2nd framebuffer handling"
grep -rn 'simple-framebuffer' /root/src/lk2nd/lk2nd /root/src/lk2nd/app /root/src/lk2nd/Documentation 2>/dev/null | head -8
echo "--- makefile"; grep -n 'msm8937' Makefile
