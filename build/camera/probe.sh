# root: load both camera drivers and the temporary hardware description; every step is written to disk
L=/var/log/nd1-cam.log; : > $L
say() { echo "$(date +%T) $*" >> $L; sync; }
for m in videodev mc v4l2-async v4l2-fwnode regmap-i2c; do modprobe $m 2>/dev/null; done
say "inserting drivers"
insmod /root/camera/nd1_s5k4h8.ko >> $L 2>&1; say "front driver rc=$?"
insmod /root/camera/nd1_imx258.ko >> $L 2>&1; say "rear driver (imx258) rc=$?"
say "applying overlay"
dmesg -C
insmod /root/camera/nd1_camov.ko >> $L 2>&1; say "overlay rc=$?"
sleep 8
say "after 8 s"
dmesg | grep -iE "s5k|imx|nd1_|cci|camss|regulator|i2c|fail|error" | grep -v "memory leak" | cut -c1-200 | tail -30 >> $L
ls /sys/bus/i2c/devices/ | tr '\n' ' ' >> $L; echo >> $L
sync
cat $L
