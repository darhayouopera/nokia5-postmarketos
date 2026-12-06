#!/usr/bin/env python3
"""Print the factory backlight (WLED) node and the mainline gpu/mdss nodes of msm8937."""
import re
t = open('/root/stockdt/stock-03.dts').read().split('\n')
for i, l in enumerate(t):
    if re.search(r'qpnp-wled|qcom,leds@d800', l) and l.rstrip().endswith('{'):
        d = 0
        for x in t[i:i+60]:
            if not re.search('interrupt|reg-names|phandle', x): print(x.strip())
            d += x.count('{') - x.count('}')
            if d <= 0: break
        break
s = open('/root/src/linux/arch/arm64/boot/dts/qcom/msm8937.dtsi').read()
i = s.index('gpu: gpu@'); print(s[i:i+1800])
w = open('/root/src/linux/arch/arm64/boot/dts/qcom/pmi8950.dtsi').read()
i = w.index('pmi8950_wled'); print(w[i-20:i+700])
