#!/bin/sh
# Keep the phone reachable: no automatic suspend (screen blanking stays). Also report how it slept and woke.
echo "--- suspend history"
journalctl -b --no-pager | grep -iE 'PM: suspend (entry|exit)|will suspend|Suspending|resumed' | tail -8
mkdir -p /etc/dconf/db/local.d /etc/dconf/db/gdm.d /etc/dconf/profile
cat > /etc/dconf/db/local.d/90-nokia-nd1 <<'EOF'
[org/gnome/settings-daemon/plugins/power]
sleep-inactive-ac-type='nothing'
sleep-inactive-battery-type='nothing'
EOF
dconf update
echo "--- profiles"; ls /etc/dconf/profile /usr/share/dconf/profile 2>/dev/null; cat /etc/dconf/profile/user /usr/share/dconf/profile/user 2>/dev/null
for u in user greetd; do
  uid=$(id -u $u 2>/dev/null) || continue
  [ -S /run/user/$uid/bus ] || continue
  for k in sleep-inactive-ac-type sleep-inactive-battery-type; do
    sudo -u $u DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$uid/bus gsettings set org.gnome.settings-daemon.plugins.power $k nothing
    echo "$u $k=$(sudo -u $u DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$uid/bus gsettings get org.gnome.settings-daemon.plugins.power $k)"
  done
done
# the login screen runs as another account with no stored settings: forbid idle suspend system-wide too
mkdir -p /etc/systemd/sleep.conf.d
printf '[Sleep]\nAllowSuspend=no\nAllowHibernation=no\nAllowSuspendThenHibernate=no\nAllowHybridSleep=no\n' > /etc/systemd/sleep.conf.d/90-nokia-nd1.conf
systemctl daemon-reload
echo "--- state"
loginctl list-sessions --no-legend
echo "backlight $(cat /sys/class/backlight/backlight/actual_brightness) wlan $(ip -4 -br addr show wlan0)"
lsmod | grep -E '^(msm|panel|novatek)'
dmesg | grep -iE 'underrun|vblank|timeout|gpu fault|hangcheck|nvt-ts' | tail -8
free -m | head -2
