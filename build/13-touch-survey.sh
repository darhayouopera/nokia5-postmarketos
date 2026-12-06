#!/bin/bash
# Can the mainline kernel drive the Nokia 5 touch controller, and what are its stock supplies?
cd /root/src/linux
f=drivers/input/touchscreen/novatek-nvt-ts.c
ls -l $f && grep -nE 'compatible|\.addr|i2c_ID|"nt|chip_id|wake_type|reset|regulator|supply|msleep' $f | head -50
cat Documentation/devicetree/bindings/input/touchscreen/novatek,nvt-ts.yaml 2>/dev/null | sed -n '1,80p'
P=/root/.local/var/pmbootstrap/cache_git/pmaports/device/testing/linux-postmarketos-qcom-msm89x7
grep -E 'NOVATEK_NVT|TOUCHSCREEN_NT' $P/config-postmarketos-qcom-msm89x7.aarch64
echo "--- stock supplies"
python3 - <<'EOF'
import re
t=open('/root/stockdt/stock-03.dts').read().split('\n')
for ph in ('0xcf','0xd0'):
    for i,l in enumerate(t):
        if l.strip()==f'phandle = <{ph}>;':
            s=i
            while not t[s].rstrip().endswith('{'): s-=1
            print(ph, t[s].strip()); print('\n'.join(x.strip() for x in t[s+1:s+8] if re.search('name|volt',x)))
EOF
grep -nE 'novatek|NVT' /root/stockdt/stock-03.dts | head
grep -n 'blsp1_i2c3' -A12 arch/arm64/boot/dts/qcom/msm8937.dtsi | head -30
