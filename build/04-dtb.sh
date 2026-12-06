#!/bin/bash
# Which device trees exist, and which one lk2nd expects for the Nokia 5 (nd1)?
R=/root/.local/var/pmbootstrap/chroot_rootfs_qcom-msm89x7
echo "--- msm8937 dtbs in image"; ls "$R"/boot/*.dtb | xargs -n1 basename | grep -E '^(msm8937|msm8917|msm8940)'
grep -l "nokia,nd1" "$R"/boot/*.dtb || echo "no dtb mentions nokia,nd1"
mkdir -p /root/src && cd /root/src
[ -d lk2nd ] || git clone -q --depth 1 --branch 23.1 https://github.com/msm8916-mainline/lk2nd.git
echo "--- lk2nd definition of nd1"
f=$(grep -rl '"nokia,nd1"' lk2nd/lk2nd/device/dts)
echo "$f"
for x in $f; do awk '/nd1/{p=1} p{print; n++} n>45{exit}' "$x"; done
echo "--- header of that file"; sed -n '1,40p' $(echo "$f" | head -1)
