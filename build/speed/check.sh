systemd-analyze 2>&1 | head -2
systemd-analyze critical-chain graphical.target 2>/dev/null | sed -n 3,7p
systemctl is-active nokia-nd1-camera nokia-nd1-keys nd1-pin.socket greetd | tr '\n' ' '; echo; systemctl --failed --no-legend | cut -c1-80
for c in front rear; do sh /usr/lib/nd1-camera/pipe.sh $c >/dev/null 2>&1; rm -f /run/f.raw; timeout 12 v4l2-ctl -d /dev/video0 --stream-mmap=4 --stream-count=3 --stream-to=/run/f.raw >/dev/null 2>&1; echo "$c camera: $(stat -c %s /run/f.raw 2>/dev/null || echo 0) bytes"; rm -f /run/f.raw; done
su user -s /bin/sh -c "XDG_RUNTIME_DIR=/run/user/10000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/10000/bus gsettings get org.gnome.desktop.interface enable-animations" 2>/dev/null || echo "(not logged in yet)"
