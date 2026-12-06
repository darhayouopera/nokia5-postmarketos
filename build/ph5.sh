set -e
W=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/phosh
cd /root/phosh-src/phosh; git checkout -q src/settings.c; python3 $W/patch.py; git diff > $W/swipe-close.patch; wc -l $W/swipe-close.patch
A=/root/.local/var/pmbootstrap/cache_git/pmaports/extra-repos/systemd/phosh
cd $A; git checkout -q APKBUILD; cp $W/swipe-close.patch .
sed -i 's/^pkgrel=1$/pkgrel=2/; s|^source="https://sources.phosh.mobi/releases/phosh/phosh-${_pkgver/_/.}.tar.xz"|source="https://sources.phosh.mobi/releases/phosh/phosh-${_pkgver/_/.}.tar.xz\n\tswipe-close.patch\n\t"|' APKBUILD
python3 /root/pmbootstrap/pmbootstrap.py --as-root checksum phosh
cp APKBUILD $W/APKBUILD
python3 /root/pmbootstrap/pmbootstrap.py --as-root build --arch aarch64 --force phosh > /root/phosh-build.log 2>&1 || { tail -40 /root/phosh-build.log; python3 /root/pmbootstrap/pmbootstrap.py --as-root log -n 60 2>/dev/null | tail -60; exit 1; }
find /root/.local/var/pmbootstrap/packages -name '*phosh*99990.59.0-r2.apk' | grep aarch64
mkdir -p $W/apk; find /root/.local/var/pmbootstrap/packages -name '*phosh*99990.59.0-r2.apk' | grep aarch64 | xargs -I{} cp {} $W/apk/
echo BUILD-OK
