#!/bin/bash
# Point pmbootstrap at the Nokia 5 (generic qcom-msm89x7 port) with a console UI.
set -e
cd /root/pmbootstrap
pmb="python3 pmbootstrap.py --as-root"
P=/root/.local/var/pmbootstrap/cache_git/pmaports
ls /root/.local/var/pmbootstrap/cache_git
git -C "$P" log -1 --format="pmaports %h %cd"
git -C "$P" rev-parse --abbrev-ref HEAD
D=$(find "$P/device" -maxdepth 2 -type d -name 'device-qcom-msm89x7')
echo "device dir: $D"
cat "$D/deviceinfo"
sed -n '1,80p' "$D/APKBUILD"
$pmb config device qcom-msm89x7
$pmb config ui console
$pmb config hostname nokia5
$pmb config user user
cat /root/.config/pmbootstrap_v3.cfg
