#!/bin/sh
uid=$(id -u user); run() { sudo -u user XDG_RUNTIME_DIR=/run/user/$uid "$@"; }
loginctl list-sessions --no-legend; pgrep -a pulseaudio
run pactl list short sinks; run pactl list short sources; run pactl list short cards; run pactl info | grep -E 'Default|Server Name'
journalctl -b --no-pager --since '-4min' | grep -i pulseaudio | grep -v sudo | tail -8 | cut -c1-220
for d in Speaker Earpiece Mic1; do alsaucm -c nokia-nd1 set _verb HiFi set _enadev $d >/dev/null && echo "$d ok" || echo "$d FAIL"; done
alsaucm -c nokia-nd1 dump text 2>&1 | head -20
