#!/bin/bash
set -e
export DEBIAN_FRONTEND=noninteractive
python3 -c 'import libfdt' 2>/dev/null || apt-get install -y -qq python3-libfdt >/dev/null
rm -rf /root/nd1/panel && mkdir -p /root/nd1/panel && cd /root/nd1/panel
python3 /root/src/lmdpg/lmdpdg.py /root/stockdt/stock-03.dtb > gen.log 2>&1 || { tail -20 gen.log; exit 1; }
ls -d */ | head -40
d=$(ls -d */ | grep -iE 'nt35521s-720p|nt35521s' | grep -vi pa050 | head -1)
echo "=== $d"; ls $d
cat $d/*.c
cat $d/*.dtsi
echo "=== stock dsi ctrl / panel power"
python3 - <<'EOF'
t=open('/root/stockdt/stock-03.dts').read().split('\n')
import re
for i in range(11740,11880):
    l=t[i]
    if re.search(r'\{|gpio|supply|vdd|backlight', l): print(i+1, l.strip()[:150])
EOF
grep -nE 'regulator-name = "(lcdb|lab|ibb|.*lcd|.*vsp|.*vsn)' /root/stockdt/stock-03.dts | head
sed -n '/nt35521s 720p video mode dsi panel/,+8p' /root/stockdt/stock-03.dts | head -12
