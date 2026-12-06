#!/bin/sh
# Make the key setup system-wide (so the package can carry it) and drop the touch debug setting.
set -e
printf "[org/gnome/shell/keybindings]\ntoggle-overview=['<Super>s']\n" > /etc/dconf/db/local.d/92-nokia-nd1-keys
dconf update
rm -f /etc/modprobe.d/nd1-touch-debug.conf
# hand over from the hand-installed unit to the packaged one
systemctl disable -q nokia-nd1-keys.service 2>/dev/null || true
