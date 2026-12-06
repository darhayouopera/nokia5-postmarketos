#!/bin/sh
# Install the panel module (held back from auto-loading) and the stage 3 dtb.
set -e
k=$(uname -r)
echo "--- gpu firmware"; ls /lib/firmware/qcom/ | grep -E '^a5(30|06|05)' | head; apk info -e linux-firmware-qcom || true
mkdir -p /lib/modules/$k/updates
cp /tmp/panel-nokia-nd1-nt35521s.ko /lib/modules/$k/updates/
echo 'blacklist panel-nokia-nd1-nt35521s' > /etc/modprobe.d/nd1-panel-test.conf
depmod $k
cp /boot/dtbs/qcom/msm8937-nokia-nd1.dtb /root/nd1-boot-backup/msm8937-nokia-nd1.stage2.dtb
cp /tmp/msm8937-nokia-nd1.dtb /boot/dtbs/qcom/msm8937-nokia-nd1.dtb
cp /tmp/msm8937-nokia-nd1.dtb /boot/msm8937-nokia-nd1.dtb
sync
sha256sum /boot/msm8937-nokia-nd1.dtb /boot/dtbs/qcom/msm8937-nokia-nd1.dtb
