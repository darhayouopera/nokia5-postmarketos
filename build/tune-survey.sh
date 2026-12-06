#!/bin/sh
# 4: allow suspend again, only on battery. Then survey memory, boot time and language support.
rm -f /etc/systemd/sleep.conf.d/90-nokia-nd1.conf; systemctl daemon-reload
cat > /etc/dconf/db/local.d/90-nokia-nd1 <<'EOF'
[org/gnome/settings-daemon/plugins/power]
sleep-inactive-ac-type='nothing'
sleep-inactive-battery-type='suspend'
sleep-inactive-battery-timeout=900
EOF
dconf update
uid=$(id -u user); run() { sudo -u user XDG_RUNTIME_DIR=/run/user/$uid DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$uid/bus "$@"; }
p=org.gnome.settings-daemon.plugins.power
if [ -S /run/user/$uid/bus ]; then run gsettings set $p sleep-inactive-ac-type nothing; run gsettings set $p sleep-inactive-battery-type suspend; run gsettings set $p sleep-inactive-battery-timeout 900; run gsettings get $p sleep-inactive-battery-type
 echo "input: $(run gsettings get org.gnome.desktop.input-sources sources)"; fi
echo "--- mem"; free -m | head -3; ps -eo rss,comm | sort -rn | head -14
echo "--- boot"; systemd-analyze 2>&1 | head -3; systemd-analyze blame | head -12
echo "--- lang"; locale -a 2>/dev/null | grep -i ru | head -3; apk info -e lang musl-locales; cat /etc/locale.conf /etc/profile.d/*locale* 2>/dev/null | head; run printenv LANG
apk add --simulate lang musl-locales 2>&1 | tail -2
zramctl 2>/dev/null | head -3
