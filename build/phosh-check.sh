#!/bin/sh
cut -d' ' -f1 /proc/uptime
systemctl get-default
ls -l /etc/systemd/system/display-manager.service 2>/dev/null
for s in display-manager greetd phosh buffyboard; do echo "$s: $(systemctl is-active $s) / $(systemctl is-enabled $s 2>/dev/null)"; done
lsmod | grep -E '^(msm|panel)'
pgrep -a 'phoc|phosh|phrog|stevia|squeekboard' | cut -c1-110
free -m | head -2
systemctl --failed --no-legend
journalctl -b --no-pager -p err | grep -iE 'phoc|phosh|phrog|greetd|msm|gpu|adreno|panel' | tail -12
