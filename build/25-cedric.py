#!/usr/bin/env python3
import re
os_ = '/root/src/linux/arch/arm64/boot/dts/qcom/'
c = open(os_ + 'msm8937-motorola-cedric.dts').read()
for m in re.finditer(r'^&(\w+)\s*\{.*?^\};', c, re.M | re.S):
    if re.search(r'adsp|apr|q6|smp2p|lpass|wcd|sound|mpss|modem|fg|smbcharger|rmtfs|memshare|wcnss_mem|venus', m.group(1)):
        print(m.group(0))
print(re.findall(r'^\t\tbattery.*?\};', c, re.M | re.S)[:1] or c[c.find('battery: battery'):c.find('battery: battery') + 500])
d = open(os_ + 'msm8937.dtsi').read().split('\n')
print('\n'.join(d[2335:2425]))
