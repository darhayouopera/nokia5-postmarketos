# root: switch on the sensor's built-in colour bars while streaming, to check the whole data path without light
sh /root/camera/pipe.sh || exit 1
modprobe i2c-dev
timeout 30 v4l2-ctl -d /dev/video0 --stream-mmap=4 --stream-count=4 --stream-skip=60 --stream-to=/run/nd1-frame.raw >/dev/null 2>&1 &
sleep 1
python3 -I - <<'PY'
import fcntl, os
fd = os.open('/dev/i2c-4', os.O_RDWR); fcntl.ioctl(fd, 0x0706, 0x10)      # force: the driver owns the address
os.write(fd, bytes([0x06, 0x00, 0x00, 0x02]))                              # test_pattern_mode = colour bars
os.write(fd, bytes([0x06, 0x00])); print('test pattern register now', os.read(fd, 2).hex())
PY
wait
python3 -I - <<'PY'
import numpy as np
a = np.fromfile('/run/nd1-frame.raw', np.uint8)[-2040 * 1224:].reshape(1224, 2040)
p = a.reshape(1224, 408, 5)[:, :, :4].reshape(1224, 1632).astype(float)
print('min %d max %d mean %.1f std %.1f' % (p.min(), p.max(), p.mean(), p.std()))
print('eight vertical stripes', ' '.join('%.0f' % s.mean() for s in np.array_split(p, 8, axis=1)))
PY
rm -f /run/nd1-frame.raw
