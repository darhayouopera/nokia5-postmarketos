#!/bin/sh
ls /sys/kernel/config/usb_gadget/; for g in /sys/kernel/config/usb_gadget/*; do echo "$g UDC='$(cat $g/UDC)' functions: $(ls $g/functions | tr '\n' ' ') links: $(ls $g/configs/*/ | tr '\n' ' ')"; done
systemctl list-units --all --no-legend 2>/dev/null | grep -iE 'usb|gadget' | cut -c1-110
systemctl list-unit-files --no-legend | grep -iE 'usb|gadget'
apk list -I 2>/dev/null | grep -iE 'usb-moded|gadget|usb-tool|networking'  | cut -d' ' -f1
echo "--- journal"
journalctl -b --no-pager | grep -iE 'usb[0-9]|gadget|usb-moded|ncm|ci_hdrc|extcon|disconnect' | tail -20 | cut -c1-180
echo "--- wifi sleep"; journalctl -b --no-pager | grep -iE 'power.?sav|wcn36xx|CTRL-EVENT-(DIS)?CONNECTED' | tail -6 | cut -c1-160
iw dev wlan0 get power_save 2>/dev/null
