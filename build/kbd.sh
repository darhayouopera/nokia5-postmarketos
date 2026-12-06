#!/bin/sh
# Load the touch module at boot and run the on-screen keyboard (buffyboard) on the text console.
set -e
apk info -L buffyboard | grep -vE 'share/(fonts|icons)' | head -20
modprobe uinput
printf 'uinput\n' > /etc/modules-load.d/nokia-nd1.conf
cat > /etc/systemd/system/buffyboard.service <<'EOF'
[Unit]
Description=On-screen keyboard for the text console
After=systemd-user-sessions.service getty@tty1.service systemd-modules-load.service
Wants=getty@tty1.service

[Service]
ExecStart=/usr/bin/buffyboard
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable -q --now buffyboard.service
sleep 5
systemctl is-active buffyboard || true
journalctl -u buffyboard -b --no-pager | tail -15
grep -E 'Name' /proc/bus/input/devices
