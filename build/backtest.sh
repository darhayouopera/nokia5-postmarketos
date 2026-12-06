#!/bin/sh
# Run on the phone as root: open Settings > About, inject Alt+Left, screenshot before and after.
export XDG_RUNTIME_DIR=/run/user/10000 WAYLAND_DISPLAY=wayland-0
U="runuser -u user -- env XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR WAYLAND_DISPLAY=wayland-0 DBUS_SESSION_BUS_ADDRESS=unix:path=$XDG_RUNTIME_DIR/bus LANG=ru_RU.UTF-8 MUSL_LOCPATH=/usr/share/i18n/locales/musl"
command -v grim >/dev/null || apk add -q grim
pkill -x gnome-control-center; sleep 1
$U sh -c 'setsid gnome-control-center system about >/dev/null 2>&1 &'
sleep 12
$U grim -s 0.5 /tmp/back-1.png
python3 -I - <<'P'
import sys, time; sys.path.insert(0, '/usr/lib/nokia-nd1-keys')
import gfkeys
kb = gfkeys.Keyboard(); time.sleep(1.5); kb.tap(gfkeys.BACK); time.sleep(0.5)
P
sleep 3
$U grim -s 0.5 /tmp/back-2.png
chmod 644 /tmp/back-1.png /tmp/back-2.png
