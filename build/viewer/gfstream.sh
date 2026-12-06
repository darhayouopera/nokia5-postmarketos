#!/bin/sh
# root: borrow the sensor pins for the kernel bus, stream frames, then always give the keys back
trap '' HUP PIPE INT TERM
cleanup() { rmmod nd1_spigpio 2>/dev/null; systemctl start nokia-nd1-keys; }
systemctl stop nokia-nd1-keys
modprobe spidev bufsiz=65536
lsmod | grep -q '^nd1_spigpio' || insmod /tmp/nd1view/nd1_spigpio.ko || { echo "MSG не удалось подключить шину"; cleanup; exit 1; }
sleep 1
PYTHONIOENCODING=utf-8 timeout 960 python3 -u -B /tmp/nd1view/gfstream.py 2>/tmp/nd1view/err.log || echo "MSG скрипт на телефоне завершился: $(tail -1 /tmp/nd1view/err.log)"
cleanup
