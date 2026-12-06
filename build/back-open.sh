export XDG_RUNTIME_DIR=/run/user/$(id -u) WAYLAND_DISPLAY=wayland-0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus LANG=ru_RU.UTF-8 XDG_CURRENT_DESKTOP=GNOME MUSL_LOCPATH=/usr/share/i18n/locales/musl
pkill -x gnome-control-ce 2>/dev/null; sleep 1
setsid gnome-control-center system about >/tmp/gcc.log 2>&1 </dev/null &
sleep 14
grim /tmp/back-1.png && echo shot1; tail -3 /tmp/gcc.log
