#!/bin/sh
set -e
cd /tmp/ndkeys
d=/usr/lib/nokia-nd1-keys
install -d $d /usr/lib/systemd/system-sleep
install -m644 gf.py gfstart.py gfkeys.py fw10.bin cfg10.bin $d/
install -m644 nokia-nd1-keys.service /etc/systemd/system/
install -m755 sleep-hook /usr/lib/systemd/system-sleep/nokia-nd1-keys
tr -d '\r' < sleep-hook > /usr/lib/systemd/system-sleep/nokia-nd1-keys
systemctl daemon-reload
systemctl enable -q nokia-nd1-keys.service
systemctl restart nokia-nd1-keys.service
sleep 6
systemctl is-active nokia-nd1-keys.service
journalctl -u nokia-nd1-keys -b --no-pager | tail -5
grep -A4 nd1-navkeys /proc/bus/input/devices | head -6
sleep 20
ps -o pid,time,comm,args | grep -E "gfkeys" | grep -v grep
