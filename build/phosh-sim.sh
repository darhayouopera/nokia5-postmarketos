#!/bin/sh
rm -f /etc/modprobe.d/nd1-panel-test.conf
apk update 2>&1 | tail -3
apk add --simulate postmarketos-ui-phosh > /tmp/phosh.sim 2>&1; echo "rc=$?"
echo "installs: $(grep -c ' Installing ' /tmp/phosh.sim)  upgrades: $(grep -c ' Upgrading ' /tmp/phosh.sim)  removals: $(grep -c ' Purging ' /tmp/phosh.sim)"
grep -E ' Purging |linux-|device-qcom|lk2nd|boot-deploy|mkinitfs|ERROR' /tmp/phosh.sim | head -30
tail -2 /tmp/phosh.sim
df -h / /boot | tail -2
free -m | head -2
