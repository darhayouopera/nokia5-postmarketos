#!/usr/bin/env python3
"""Patch the touch driver with a raw dump, and survey vibrator / flash / sensors / modem support."""
import re, glob, os
p = '/root/nd1/nvt/novatek-nvt-ts.c'
t = open(p).read()
if 'NVT_TS_DUMP' not in t:
    t = t.replace('#define NVT_TS_KEY_BYTES		2', '#define NVT_TS_KEY_BYTES		2\n#define NVT_TS_DUMP			36 /* extra bytes read for diagnosis */')
    t = t.replace('NVT_TS_MAX_TOUCHES + NVT_TS_KEY_BYTES];', 'NVT_TS_MAX_TOUCHES + NVT_TS_KEY_BYTES + NVT_TS_DUMP];')
    t = t.replace('data->max_touches * NVT_TS_TOUCH_SIZE + NVT_TS_KEY_BYTES);\n\tif (error)', 'data->max_touches * NVT_TS_TOUCH_SIZE + NVT_TS_KEY_BYTES + NVT_TS_DUMP);\n\tif (error)')
    t = t.replace('\ttouch = &data->buf[data->max_touches * NVT_TS_TOUCH_SIZE];\n', '\tdev_dbg(dev, "raw %*ph | %*ph\\n", 12, data->buf, 38, &data->buf[60]);\n\n\ttouch = &data->buf[data->max_touches * NVT_TS_TOUCH_SIZE];\n', 1)
    open(p, 'w').write(t)
print('dump lines', t.count('NVT_TS_DUMP'))
lines = open('/root/stockdt/stock-03.dts').read().split('\n')
def grep(title, pat, n=14):
    print('=====', title)
    c = 0
    for i, l in enumerate(lines):
        if re.search(pat, l, re.I):
            print(i + 1, l.strip()[:150]); c += 1
            if c >= n: break
grep('vibrator', r'qpnp-haptic|vibrator|qcom,haptic')
grep('flash/torch', r'qpnp-flash|led:torch|led:flash|camera-flash|flashlight|gpio-flash')
grep('sensors', r'accel|bma2|bmi1|lis2|mc3xxx|kxtj|ltr5|stk3|apds|tmd2|proximity|ssc|sensors')
os.chdir('/root/src/linux')
for f in ['arch/arm64/boot/dts/qcom/pmi8950.dtsi']:
    s = open(f).read()
    for lab in ('pmi8950_haptics', 'pmi8950_flash'):
        i = s.find(lab + ':'); print(s[i:i + 260] if i >= 0 else lab + ' missing')
for f in glob.glob('arch/arm64/boot/dts/qcom/msm89[34]*dts*'):
    s = open(f).read()
    hits = sorted(set(re.findall(r'^&(modem\w*|bam_dmux\w*|pmi8950_haptics|pmi8950_flash|mpss)\b', s, re.M)))
    if hits: print(os.path.basename(f), hits)
cfg = open('/root/nd1/phone.config').read()
print('\n'.join(l for l in cfg.split('\n') if re.search(r'(HAPTICS|VIBRA)\w*=|LEDS_QCOM\w*=|QCOM_Q6V5_MSS=|QCOM_BAM_DMUX=|LEDS_QPNP\w*=', l)))
EOF = None
