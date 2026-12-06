#!/bin/sh
echo MARK
printf '[connection]\n# wcn36xx drops incoming connections in power save\nwifi.powersave=2\n' > /etc/NetworkManager/conf.d/90-nokia-nd1-wifi.conf
nmcli general reload conf 2>&1
cat /usr/lib/usb-signaller/usb-signaller.toml
ls /etc/usb-signaller /usr/bin/usb-signal* 2>&1
usb-signaller --help 2>&1 | head -20
busctl list --no-pager | grep -iE 'usb'
for n in $(busctl list --no-pager --acquired | grep -iE 'usb' | awk '{print $1}'); do busctl tree --list $n; for o in $(busctl tree --list $n); do busctl introspect $n $o --no-pager | grep -E 'method|signal' | grep -v freedesktop; done; done
strings /usr/bin/usb-signaller | grep -iE '\.toml|/etc/' | head
