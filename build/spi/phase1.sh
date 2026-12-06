# attach the bus; every step is logged and synced so that a reset leaves a trace
L=/root/spi7.log
say() { echo "$(date +%T) $*" | tee -a $L; sync; }
: > $L
say "stop keys"; systemctl stop nokia-nd1-keys
say "spidev"; rmmod spidev 2>/dev/null; modprobe spidev bufsiz=65536
dmesg -C
say "insmod overlay"; insmod /tmp/nd1_spi7ov.ko; say "insmod rc=$?"
sleep 4; say "still alive"
say "masters: $(ls /sys/class/spi_master | tr '\n' ' ') devs: $(ls /dev/spidev* 2>&1)"
dmesg | tail -15 | cut -c1-170
