#!/bin/sh
# root: run the new sensor service in place of the keys service until the next reboot.  try.sh [off]
d=/root/finger-dev
u=/run/systemd/system/nokia-nd1-keys.service.d
if [ "$1" = off ]; then
  systemctl stop nokia-nd1-keys; rm -rf $u; systemctl daemon-reload; systemctl start nokia-nd1-keys; exit
fi
python3 -B $d/calibrate.py
install -m 644 $d/net.reactivated.Fprint.conf /etc/dbus-1/system.d/
install -m 644 $d/ru.nd1.finger.policy /usr/share/polkit-1/actions/
systemctl reload dbus
systemctl stop nokia-nd1-keys
mkdir -p $u
cat > $u/try.conf <<UNIT
[Service]
ExecStart=
ExecStartPre=/sbin/modprobe spidev bufsiz=65536
ExecStartPre=/bin/sh -c 'lsmod | grep -q ^nd1_spigpio || { insmod $d/nd1_spigpio.ko; sleep 2; }'
ExecStart=/usr/bin/python3 -I -B $d/sensord.py
ExecStopPost=-/sbin/rmmod nd1_spigpio
UNIT
systemctl daemon-reload
systemctl start nokia-nd1-keys
