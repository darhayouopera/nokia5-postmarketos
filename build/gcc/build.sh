#!/bin/sh
# WSL pmos: build gnome-control-center 51.2.1-r100 with the nd1 PIN row
set -e
W=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/gcc
V=gnome-control-center-51.2.1
cd /root/gcc-src
rm -rf work; mkdir -p work/x; tar -xJf $V.tar.xz -C work/x
U=panels/system/users
mkdir -p work/a/panels/system work/b/panels/system
cp -r work/x/$V/$U work/a/$U; cp -r work/x/$V/$U work/b/$U
python3 -I $W/patch.py work/b
(cd work && diff -ru a b > $W/nd1-pin-row.patch) || [ $? = 1 ]
wc -l $W/nd1-pin-row.patch
A=/root/.local/var/pmbootstrap/cache_git/pmaports
P=$A/temp/gnome-control-center; mkdir -p $P; cp APKBUILD $P/
for f in README.alpine gnome-control-center.pre-install gnome-control-center.pre-upgrade; do
  [ -f $f ] || wget -q -O $f "https://gitlab.alpinelinux.org/alpine/aports/-/raw/master/community/gnome-control-center/$f"
  cp $f $P/
done
cp $P/gnome-control-center.pre-install $P/gnome-control-center.pre-upgrade   # in aports it is a symlink
cp $W/nd1-pin-row.patch $P/
sed -i 's/^pkgrel=0$/pkgrel=100/; s|^\tREADME.alpine$|\tREADME.alpine\n\tnd1-pin-row.patch|' $P/APKBUILD
grep -nE "^pkgrel|nd1|^arch" $P/APKBUILD
python3 /root/pmbootstrap/pmbootstrap.py --as-root checksum gnome-control-center
cp $P/APKBUILD $W/APKBUILD
python3 /root/pmbootstrap/pmbootstrap.py --as-root build --arch aarch64 --force gnome-control-center > /root/gcc-build.log 2>&1 || { tail -30 /root/gcc-build.log; python3 /root/pmbootstrap/pmbootstrap.py --as-root log -n 120 2>/dev/null | grep -vE "^\[" | tail -60; exit 1; }
mkdir -p $W/apk
find /root/.local/var/pmbootstrap/packages -name 'gnome-control-center*51.2.1-r100.apk' | grep aarch64 | xargs -I{} cp {} $W/apk/
ls -l $W/apk
echo BUILD-OK
