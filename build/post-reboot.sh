echo "uptime $(cut -d. -f1 /proc/uptime)s"
systemctl is-active greetd NetworkManager nokia-nd1-keys nd1-pin.socket | tr '\n' ' '; echo
echo "failed units: $(systemctl --failed --no-legend | awk '{print $2}' | tr '\n' ' ')"
journalctl -b -u nokia-nd1-keys -o cat --no-pager | grep -E "ready|fingerprint|session|screen|rror|Trace|File|load" | tail -8
P=$(systemctl show -p MainPID --value nokia-nd1-keys); tr '\0' ' ' < /proc/$P/cmdline; echo
lsmod | grep -cE "^nd1_spigpio"; ls /dev/spidev*; cat /sys/module/spidev/parameters/bufsiz; ls /var/lib/nd1-finger/ | tr '\n' ' '; echo; ls /run/nd1-finger | tr '\n' ' '; echo
busctl --system call net.reactivated.Fprint /net/reactivated/Fprint/Device/0 net.reactivated.Fprint.Device ListEnrolledFingers s user
nd1-pin status; apk list -I 2>/dev/null | grep -E "^(nokia-nd1|gnome-control-center-51)" | cut -d' ' -f1 | tr '\n' ' '; echo
S=$(loginctl list-sessions --no-legend | awk '/seat0/{print $1; exit}'); loginctl show-session $S -p LockedHint; ip -4 -br addr show wlan0
