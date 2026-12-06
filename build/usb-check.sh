#!/bin/sh
echo "uptime $(cut -d' ' -f1 /proc/uptime)"
journalctl --list-boots --no-pager | tail -4
echo "--- end of previous boot"; journalctl -b -1 --no-pager | tail -12 | cut -c1-170
echo "--- usb"
for u in /sys/class/udc/*; do echo "$(basename $u) state=$(cat $u/state) function=$(cat $u/function)"; done
cat /sys/kernel/config/usb_gadget/*/UDC 2>/dev/null
ip -br addr | grep -E 'usb|ncm'
dmesg | grep -iE 'ci_hdrc|gadget|usb_phy|extcon|smbchg|charger' | tail -8
for p in /sys/class/power_supply/*; do echo "$(basename $p): online=$(cat $p/online 2>/dev/null) status=$(cat $p/status 2>/dev/null) V=$(cat $p/voltage_now 2>/dev/null)"; done
