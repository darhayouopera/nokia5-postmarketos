#!/bin/sh
# 9: Russian on-screen/keyboard layout, drop services that make no sense on this phone.
cat > /etc/dconf/db/local.d/91-nokia-nd1-input <<'EOF'
[org/gnome/desktop/input-sources]
sources=[('xkb', 'us'), ('xkb', 'ru')]
EOF
dconf update
uid=$(id -u user)
[ -S /run/user/$uid/bus ] && sudo -u user DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$uid/bus gsettings set org.gnome.desktop.input-sources sources "[('xkb', 'us'), ('xkb', 'ru')]"
# qbootctl is for A/B slot phones (always failed here); fwupd has nothing to update on this hardware
systemctl mask -q qbootctl.service fwupd.service fwupd-refresh.timer 2>/dev/null
systemctl stop -q fwupd.service 2>/dev/null; systemctl reset-failed
systemctl --failed --no-legend | wc -l
cat /etc/locale.conf
