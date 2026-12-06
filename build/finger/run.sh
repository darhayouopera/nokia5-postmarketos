#!/bin/sh
# root: borrow the sensor for one fingerprint tool, then give the keys back:  run.sh collect.py
trap '' HUP PIPE
d=$(dirname "$0")
systemctl stop nokia-nd1-keys
modprobe spidev bufsiz=65536
insmod $d/nd1_spigpio.ko && sleep 2 && timeout 1600 python3 -B $d/"$1"
rmmod nd1_spigpio
systemctl start nokia-nd1-keys
