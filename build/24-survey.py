#!/usr/bin/env python3
"""Survey the factory device tree and kernel sources for battery gauge, audio, nav keys and fingerprint."""
import re, glob, os
lines = open('/root/stockdt/stock-03.dts').read().split('\n')

def block(i, maxn=40):
    d, out = 0, []
    for x in lines[i:i+maxn]:
        if not re.search(r'phandle|interrupt-names|reg-names|pinctrl-\d', x):
            out.append(x.strip()[:150])
        d += x.count('{') - x.count('}')
        if d <= 0:
            break
    return out

def show(title, pat, maxn=40, count=3):
    print('=====', title)
    n = 0
    for i, l in enumerate(lines):
        if re.search(pat, l) and l.rstrip().endswith('{'):
            print('\n'.join(block(i, maxn)))
            n += 1
            if n >= count:
                break

def grep(title, pat, count=30):
    print('=====', title)
    n = 0
    for i, l in enumerate(lines):
        if re.search(pat, l, re.I):
            print(i + 1, l.strip()[:160])
            n += 1
            if n >= count:
                break

grep('fingerprint', r'fingerprint|fpc|goodix|gf[0-9]{3}|egistec|etspi|silead|sunwave|focaltech.*fp', 25)
grep('nav keys', r'virtual.?key|key-?codes|display-coords|nvt.*key|tp.*key|capkey', 25)
show('sound card', r'^\s*sound(@[0-9a-f]+)? \{', 80, 1)
grep('amps', r'tfa98|aw87|aw88|max989|ext-?pa|spk.*amp|speaker.*gpio|hph.*switch|us-euro', 20)
show('gauge', r'qcom,fg(@\w+)? \{|qcom,qpnp-fg', 30, 1)
show('vm-bms', r'qcom,vmbms|qcom,qpnp-linear|qcom,bms', 30, 1)
grep('battery profile', r'qcom,battery-type|fg-profile|qcom,nom-batt-capacity|qcom,fg-profile', 10)

src = '/root/src/linux'
print('===== kernel gauge drivers')
os.chdir(src)
for f in glob.glob('drivers/power/supply/*'):
    if re.search(r'qcom|pmi|qg|bms|fg', os.path.basename(f)):
        print(f)
for f in glob.glob('arch/arm64/boot/dts/qcom/msm89[134]*'):
    t = open(f).read()
    hits = sorted(set(re.findall(r'&(pmi8950_fg\w*|pm8937_bms\w*|pm8916_bms\w*|sound_card|sound|lpass\w*|q6afedai|wcd_codec|pm8937_codec|pm8916_codec)\b', t)))
    if hits:
        print(os.path.basename(f), hits)
for f in ['arch/arm64/boot/dts/qcom/pmi8950.dtsi', 'arch/arm64/boot/dts/qcom/pm8937.dtsi']:
    t = open(f).read()
    print(os.path.basename(f), re.findall(r'^\s*(\w+): [\w-]+@[0-9a-f]+', t, re.M))
cfg = open('/root/nd1/phone.config').read()
print('\n'.join(l for l in cfg.split('\n') if re.search(r'(BATTERY|CHARGER)_\w*(QCOM|PM|FG|BMS)\w*=|SND_SOC_(MSM8916|QDSP6|APQ8016|SM8250|MSM8953|AW8|TFA|MAX989)\w*=|INPUT_FPC|FPRINT', l)))
