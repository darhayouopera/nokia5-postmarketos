# run on the phone as root: attach the kernel software SPI bus and test the sensor
L=/root/spigpio.log
say() { echo "$(date +%T) $*" | tee -a $L; sync; }
: > $L
say "stop keys"; systemctl stop nokia-nd1-keys
say "spidev"; rmmod spidev 2>/dev/null; modprobe spidev bufsiz=65536
dmesg -C
say "insmod overlay"; insmod /tmp/nd1_spigpio.ko; say "insmod rc=$?"
sleep 3; say "masters: $(ls /sys/class/spi_master | tr '\n' ' ') devs: $(ls /dev/spidev* 2>&1)"
dmesg | tail -8 | cut -c1-170
if ls /dev/spidev* >/dev/null 2>&1; then say "sensor test"; timeout 60 python3 -I /tmp/gfspi.py 2>&1 | tail -8; say "test done"; fi
systemctl start nokia-nd1-keys
