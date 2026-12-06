#!/bin/sh
uid=$(id -u user); run() { sudo -u user XDG_RUNTIME_DIR=/run/user/$uid "$@"; }
pgrep -u user -a 'pipewire|pulseaudio|wireplumber' | cut -c1-100
for u in wireplumber pipewire pulseaudio; do echo "$u $(run systemctl --user is-active $u)"; done
run systemctl --user restart wireplumber; sleep 8
run wpctl status 2>/dev/null | sed -n '/^Audio/,/^Video/p' | head -30
command -v pactl && run pactl list short sinks
run pactl list cards 2>/dev/null | grep -E 'Name:|Profile|Active' | head -20
