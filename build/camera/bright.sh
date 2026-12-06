# root: capture at several gain/exposure settings, print numbers only, delete the frames
sh /root/camera/pipe.sh || exit 1
S=$(grep -l s5k4h8 /sys/class/video4linux/v4l-subdev*/name | head -1); S=/dev/$(basename $(dirname $S))
for set in "24 1244 32" "1500 2700 256" "1500 2700 1024"; do
  set -- $set
  v4l2-ctl -d $S --set-ctrl=vertical_blanking=$1; v4l2-ctl -d $S --set-ctrl=exposure=$2,analogue_gain=$3
  timeout 25 v4l2-ctl -d /dev/video0 --stream-mmap=4 --stream-count=3 --stream-skip=6 --stream-to=/run/nd1-frame.raw >/dev/null 2>&1 || { echo "stream failed"; continue; }
  python3 -I - "$1 $2 $3" <<'PY'
import numpy as np, sys
a = np.fromfile('/run/nd1-frame.raw', np.uint8)[-2040 * 1224:].reshape(1224, 2040)
p = a.reshape(1224, 408, 5)[:, :, :4].reshape(1224, 1632).astype(float)
print('vblank/exp/gain %-16s min %3d max %3d mean %6.1f std %5.1f | colour quadrants %s | 8x8 block contrast %.1f' % (sys.argv[1], p.min(), p.max(), p.mean(), p.std(),
      ' '.join('%.1f' % p[y::2, x::2].mean() for y in (0, 1) for x in (0, 1)), p.reshape(8, 153, 8, 204).mean((1, 3)).std()))
PY
done
rm -f /run/nd1-frame.raw
