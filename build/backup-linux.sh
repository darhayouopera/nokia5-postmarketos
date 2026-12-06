#!/bin/sh
# Make a restorable archive of the installed system (root + boot) plus the facts needed to rebuild it.
set -e
apk add -q tar zstd sfdisk 2>/dev/null || apk add -q tar zstd
w=/var/tmp/nd1-backup; rm -rf $w; mkdir -p $w
{ cat /etc/fstab; echo; blkid; echo; sfdisk -d /dev/loop0 2>/dev/null || fdisk -l /dev/loop0; echo; uname -a; } > $w/layout.txt
apk info -v 2>/dev/null | sort > $w/packages.txt
journalctl --rotate -q 2>/dev/null || true
tar --create --numeric-owner --xattrs --xattrs-include='*' --acls --one-file-system --warning=no-file-changed --warning=no-file-removed \
    --exclude=./var/tmp/nd1-backup --exclude=./var/cache/apk/'*' --exclude=./etc/sudoers.d/90-claude-temp --exclude=./var/log/journal/'*' --exclude=./var/lib/nd1-finger/'*' --exclude=./var/tmp/'*' --exclude=./root/finger-dev --exclude=./root/pin-dev --exclude=./tmp/'*' -C / . 2>$w/tar-root.log | zstd -q -T0 -3 > $w/rootfs.tar.zst || true
tar --create --numeric-owner --one-file-system -C /boot . | zstd -q -T0 -3 > $w/boot.tar.zst
zstd -qt $w/rootfs.tar.zst $w/boot.tar.zst
echo "entries root: $(zstd -dc $w/rootfs.tar.zst | tar -t | wc -l)"
grep -v 'socket ignored' $w/tar-root.log | tail -5
(cd $w && sha256sum rootfs.tar.zst boot.tar.zst layout.txt packages.txt > SHA256SUMS.txt)
chown -R user $w; chmod 700 $w; ls -l $w
