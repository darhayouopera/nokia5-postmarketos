#!/bin/sh
apk info -L usb-moded-notify usb-moded-notify-systemd usb-signaller usb-signaller-systemd 2>/dev/null | grep -vE 'locale|^$'
cat /usr/lib/systemd/user/usb-moded-notify.service 2>/dev/null
strings /usr/bin/usb-moded-notify | grep -oiE '(charging_only|developer_mode|set_mode|disconnect|lock)[a-z_]*' | sort | uniq -c
journalctl -b --no-pager | grep -iE 'usb-moded|notify' | tail -8 | cut -c1-170
grep -rl 'usb-signaller\|usbmoded\|usb_moded\|set_mode' /usr/share/dbus-1 /usr/lib/udev/rules.d /etc/udev/rules.d 2>/dev/null | head
journalctl -b --no-pager --since 01:23:00 --until 01:23:35 | tail -15 | cut -c1-170
echo "--- wifi/sleep config"; cat /etc/NetworkManager/conf.d/90-nokia-nd1-wifi.conf; ls /etc/systemd/sleep.conf.d/
