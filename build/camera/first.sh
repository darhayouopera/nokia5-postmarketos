sh /root/camera/pipe.sh || exit 1
v4l2-ctl -d /dev/video0 --get-fmt-video | grep -E "Width|Pixel|Bytes|Size"
S=$(grep -l s5k4h8 /sys/class/video4linux/v4l-subdev*/name | head -1); S=/dev/$(basename $(dirname $S))
v4l2-ctl -d $S --list-ctrls | grep -E "exposure|gain|blank"
rm -f /run/nd1-frame.raw; dmesg -C
timeout 25 v4l2-ctl -d /dev/video0 --stream-mmap=4 --stream-count=12 --stream-skip=8 --stream-to=/run/nd1-frame.raw 2>&1 | tr -d '<' | tail -3; echo "rc=$?"
ls -l /run/nd1-frame.raw | awk '{print $5, "bytes"}'
dmesg | grep -iE "camss|vfe|csi|s5k|timeout|error" | cut -c1-170 | tail -8
python3 -I - <<'PY'
import numpy as np, os
size = os.path.getsize('/run/nd1-frame.raw')
if size:
    n = size // 4; a = np.fromfile('/run/nd1-frame.raw', np.uint8)
    stride = n // 1224
    f = a[(n * 3):(n * 4)].reshape(1224, stride)[:, :1632 * 5 // 4]
    p = f.reshape(1224, -1, 5)[:, :, :4].reshape(1224, 1632)       # upper 8 bits of the packed 10 bit pixels
    print('stride %d | min %d max %d mean %.1f std %.1f | row-mean spread %.1f' % (stride, p.min(), p.max(), p.mean(), p.std(), p.mean(1).std()))
    print('bayer quadrant means', ' '.join('%.1f' % p[y::2, x::2].mean() for y in (0, 1) for x in (0, 1)))
    print('difference between consecutive frames %.2f' % np.abs(a[n * 2:n * 3].astype(int) - a[n * 3:].astype(int)).mean())
PY
