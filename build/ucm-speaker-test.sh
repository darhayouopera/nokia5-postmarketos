#!/bin/sh
python3 -I /tmp/ucm-speaker.py || exit 1
alsaucm -c nokia-nd1 set _verb HiFi set _enadev Speaker && echo "UCM speaker: OK"
alsaucm -c nokia-nd1 set _verb HiFi set _enadev Earpiece && echo "UCM earpiece: OK"
for u in $(loginctl list-users --no-legend | awk '{print $2}'); do
  id=$(id -u $u); echo "== audio session of $u"
  pkill -u $u -x pulseaudio; sleep 6
  e="env XDG_RUNTIME_DIR=/run/user/$id"
  sudo -u $u $e pactl list sinks 2>&1 | grep -E 'Name:|\[Out\]|Active Port|^\s+Volume' | head -14
done
