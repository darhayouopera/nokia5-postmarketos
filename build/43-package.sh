#!/bin/bash
# Build nokia-nd1-support from build/pkg (APKBUILD + payload.tar taken from the phone)
set -e
W=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/pkg
P=/root/.local/var/pmbootstrap/cache_git/pmaports/temp/nokia-nd1-support
mkdir -p $P
for f in APKBUILD nokia-nd1-support.post-install; do tr -d '\r' < $W/$f > $P/$f; done
cp $P/nokia-nd1-support.post-install $P/nokia-nd1-support.post-upgrade
cp $W/payload.tar $P/
pb() { python3 /root/pmbootstrap/pmbootstrap.py --as-root "$@"; }
pb checksum nokia-nd1-support
pb build --arch aarch64 --force nokia-nd1-support
a=$(find /root/.local/var/pmbootstrap/packages -name 'nokia-nd1-support-1-r5.apk' | grep aarch64 | head -1)
cp "$a" $W/
tar -tzf "$a" 2>/dev/null | grep -v '/$'
cp $P/APKBUILD $W/APKBUILD.built
