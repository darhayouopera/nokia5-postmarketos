# root: borrow the sensor pins for the kernel bus, watch for touches, then give the keys back
systemctl stop nokia-nd1-keys
modprobe spidev bufsiz=65536
insmod /tmp/nd1_spigpio.ko && sleep 2 && timeout 540 python3 -B /tmp/gfwatch.py
rmmod nd1_spigpio
systemctl start nokia-nd1-keys
