#!/bin/sh
# The initramfs loads the packaged q6afe before updates/ is consulted: move the packaged one aside (kept for rollback).
set -e
k=$(uname -r)
orig=/lib/modules/$k/kernel/sound/soc/qcom/qdsp6/q6afe.ko.zst
mkdir -p /root/nd1-boot-backup/orig-modules
[ -f $orig ] && mv $orig /root/nd1-boot-backup/orig-modules/
depmod $k
sh /tmp/mkinitfs-safe.sh
