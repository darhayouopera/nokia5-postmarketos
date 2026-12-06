# root: rear camera: colour bars from the sensor (data path and colour order), then one real exposure; numbers only
sh /root/camera/pipe.sh rear || exit 1
v4l2-ctl -d /dev/video0 --get-fmt-video | grep -E "Width|Pixel|Bytes|Size"
S=$(grep -l imx258 /sys/class/video4linux/v4l-subdev*/name | head -1); S=/dev/$(basename $(dirname $S))
v4l2-ctl -d $S --list-ctrls | grep -E "exposure|gain|blank|pattern"
for pat in 2 0; do
  v4l2-ctl -d $S --set-ctrl=test_pattern=$pat
  rm -f /run/nd1-frame.raw; dmesg -C
  timeout 25 v4l2-ctl -d /dev/video0 --stream-mmap=4 --stream-count=3 --stream-skip=8 --stream-to=/run/nd1-frame.raw >/dev/null 2>&1; echo "== test pattern $pat: rc=$?"
  dmesg | grep -iE "camss|vfe|csi|imx|timeout|error" | cut -c1-170 | tail -5
  python3 -I - <<'PY'
import numpy as np, os, subprocess, re
out = subprocess.run(['v4l2-ctl', '-d', '/dev/video0', '--get-fmt-video'], capture_output=True, text=True).stdout
stride, size = (int(re.search(k + r'\s*:\s*(\d+)', out).group(1)) for k in ('Bytes per Line', 'Size Image'))
if os.path.getsize('/run/nd1-frame.raw') >= size:
    a = np.fromfile('/run/nd1-frame.raw', np.uint8)[-size:].reshape(-1, stride)[:1560, :2630]
    p = a.reshape(1560, 526, 5)[:, :, :4].reshape(1560, 2104).astype(float)
    print('min %d max %d mean %.1f std %.1f' % (p.min(), p.max(), p.mean(), p.std()))
    for i, s in enumerate(np.array_split(p[200:1300], 8, axis=1)):
        s = s[:, 20:-20]; s = s[:, :s.shape[1] // 2 * 2]
        print('stripe %d  2x2 cell: %s' % (i, ' '.join('%3.0f' % s[y::2, x::2].mean() for y in (0, 1) for x in (0, 1))))
PY
done
rm -f /run/nd1-frame.raw
