# read-only observation of the Settings enrolment: no input is sent. No screenshots while a PIN prompt or the lock screen may be up.
export XDG_RUNTIME_DIR=/run/user/10000 WAYLAND_DISPLAY=wayland-0
d=$(mktemp -d /tmp/watch.XXXXXX); chmod 755 $d; echo $d > /tmp/watch.dir
S=$(loginctl list-sessions --no-legend | awk '/seat0/{print $1; exit}')
start=$(date +%T); i=0; last=
while [ $i -lt 26 ]; do
  i=$((i+1)); n=$(printf %02d $i)
  auth=$(ps -eo args | grep -c '[p]olkit-agent-helper')
  lock=$(loginctl show-session $S -p LockedHint --value)
  osk=$(runuser -u user -- env XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR DBUS_SESSION_BUS_ADDRESS=unix:path=$XDG_RUNTIME_DIR/bus gdbus call --session --timeout 2 --dest sm.puri.OSK0 --object-path /sm/puri/OSK0 --method org.freedesktop.DBus.Properties.Get sm.puri.OSK0 Visible 2>/dev/null)
  if [ "$auth" = 0 ] && [ "$lock" = no ]; then
    runuser -u user -- env XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR WAYLAND_DISPLAY=$WAYLAND_DISPLAY timeout 3 grim -s 0.5 - > $d/$n.png 2>/dev/null
    h=$(md5sum < $d/$n.png)
    echo "$n $(date +%T) osk=$osk shot"
  else
    echo "$n $(date +%T) osk=$osk skipped (auth=$auth locked=$lock)"
  fi
  sleep 3
done
echo "== service log"; journalctl -u nokia-nd1-keys --since $start -o cat --no-pager | grep -vE '^pam_' | tail -30
chmod 644 $d/*.png 2>/dev/null
