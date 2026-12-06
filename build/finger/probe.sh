S=$(loginctl list-sessions --no-legend | awk '/seat0/{print $1; exit}')
echo "time $(date +%T) stream=$(pgrep -f '[g]fstream.py' | wc -l) keys=$(systemctl is-active nokia-nd1-keys) session=$S"
q() { loginctl show-session $S -p LockedHint -p Active -p IdleHint | tr '\n' ' '; U="runuser -u user -- env XDG_RUNTIME_DIR=/run/user/10000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/10000/bus"; $U gdbus call --session --timeout 3 --dest org.gnome.ScreenSaver --object-path /org/gnome/ScreenSaver --method org.gnome.ScreenSaver.GetActive; }
echo "before: $(q)"
loginctl lock-session $S; sleep 5; echo "after lock: $(q)"
loginctl unlock-session $S; sleep 5; echo "after unlock: $(q)"
echo "== vibrator"
for d in /sys/class/input/event*; do n=$(cat $d/device/name); c=$(cat $d/device/capabilities/ff); [ "$c" != 0 ] && echo "$(basename $d) $n ff=$c"; done
grep -iE "vib|haptic" /proc/bus/input/devices | head -3; ls /sys/class/leds | grep -i vib; which fbcli
$(true); apk list -I 2>/dev/null | grep -E "^(feedbackd|py3-numpy|py3-dbus|py3-gobject3)-" | cut -d' ' -f1
echo "numpy available: $(apk list py3-numpy 2>/dev/null | head -1 | cut -d' ' -f1)"
echo "== ssh"; sshd -T 2>/dev/null | grep -E "^(passwordauthentication|kbdinteractiveauthentication|permitrootlogin|pubkeyauthentication) "; systemctl is-active sshd
