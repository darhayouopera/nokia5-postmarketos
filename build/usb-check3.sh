#!/bin/sh
echo MARK
for p in postmarketos-usb-moded postmarketos-usb-moded-default-profile-developer usb-moded-notify; do echo "== $p"; apk info -L $p | grep -vE 'locale|^$' | tail -n +2 | head -15; done
echo "== usb-signaller owner"; f=$(command -v usb-signaller); echo $f; apk info -W $f /usr/lib/systemd/system/usb-signaller.service
cat /usr/lib/systemd/system/usb-signaller.service
ls /etc/usb-signaller* /usr/share/usb-signaller* /etc/usb-moded /usr/share/usb-moded 2>/dev/null
echo "== journal"; journalctl -b --no-pager -u usb-signaller -u unudhcpd@usb0 | tail -45 | cut -c1-170
echo "== gadget"; ls /sys/kernel/config/usb_gadget/ /config/usb_gadget 2>&1; mount | grep configfs
echo "== state"; cat /sys/class/udc/ci_hdrc.0/state; ip -br addr | grep -E 'usb|wlan'
dmesg | grep -iE 'wcn36xx' | tail -4
nmcli -g 802-11-wireless.powersave connection show "$(nmcli -t -f NAME,TYPE connection show --active | grep wireless | cut -d: -f1)"
