#!/bin/sh
# ALSA UCM profile for the Nokia 5: same codec wiring as the Motorola G5S (potter) profile, without the speaker (no amp driver yet).
set -e
U=/usr/share/alsa/ucm2
mkdir -p $U/conf.d/nokia-nd1 $U/Nokia/nd1
sed 's#/Motorola/potter/HiFi.conf#/Nokia/nd1/HiFi.conf#' $U/conf.d/motorola-hannah/motorola-hannah.conf > $U/conf.d/nokia-nd1/nokia-nd1.conf
python3 - <<'EOF' 2>/dev/null || awk '/^SectionDevice."Speaker"/{skip=1} skip&&/^}/{skip=0;next} !skip' /usr/share/alsa/ucm2/Motorola/potter/HiFi.conf | sed '/"Speaker"/d; s/Motorola G5 Plus/Nokia 5/; s/PM8953 codec/PM8937 codec/' > /usr/share/alsa/ucm2/Nokia/nd1/HiFi.conf
raise SystemExit(1)
EOF
grep -n 'Section\|Conflict' $U/Nokia/nd1/HiFi.conf | head -30
alsaucm -c nokia-nd1 list _verbs
alsaucm -c nokia-nd1 set _verb HiFi set _enadev Earpiece && echo UCM-OK
systemctl --user --version >/dev/null 2>&1 || true
EOF_MARK=1
uid=$(id -u user)
sudo -u user XDG_RUNTIME_DIR=/run/user/$uid systemctl --user restart wireplumber pipewire pipewire-pulse
sleep 8
sudo -u user XDG_RUNTIME_DIR=/run/user/$uid wpctl status | sed -n '/^Audio/,/^Video/p' | head -30
