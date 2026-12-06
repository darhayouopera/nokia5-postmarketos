#!/usr/bin/env python3
import re
q = '/root/src/linux/arch/arm64/boot/dts/qcom/'
def nodes(f, pat):
    c = open(q + f).read()
    for m in re.finditer(r'^&(\w+)\s*\{.*?^\};', c, re.M | re.S):
        if re.search(pat, m.group(1)): print('#', f); print(m.group(0))
nodes('msm8937-motorola-cedric.dts', r'haptics|flash')
nodes('msm8940-xiaomi-santoni.dts', r'modem|bam_dmux|mpss|mba|smsm')
nodes('msm8940.dtsi', r'modem')
d = open(q + 'msm8937.dtsi').read()
print([l.strip() for l in d.split('\n') if re.search(r'^\s*(\w+): .*(modem|bam-dmux|mba|memshare)', l)])
for lab in ('modem: remoteproc', 'bam_dmux_dma:'):
    i = d.find(lab); print(re.findall(r'status = "\w+"|compatible = "[^"]+"', d[i:i + 2500])[:3])
s = open('/root/stockdt/stock-03.dts').read()
for name in ('qcom,haptic@c000', 'led:torch_0', 'led:flash_0'):
    i = s.find(name); b = s[i:i + 900]
    print('== stock', name, [l.strip() for l in b.split('\n') if re.search(r'vmax|wave|actuator|current|ilim|mode|play-rate|duration', l)][:12])
EOF = None
