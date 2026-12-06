# Local package: everything added by hand to make the Nokia 5 (nd1) work
pkgname=nokia-nd1-support
pkgver=1
pkgrel=3
pkgdesc="Nokia 5 (nd1): device tree, extra drivers, audio profile and settings"
url="https://postmarketos.org"
arch="aarch64"
license="GPL-2.0-only"
# the modules and the device tree are built for exactly this kernel
depends="linux-postmarketos-qcom-msm89x7=7.1.3-r1 python3 py3-libgpiod py3-numpy py3-gobject3 polkit dbus"
install="$pkgname.post-install $pkgname.post-upgrade"
options="!check !strip !tracedeps"
source="payload.tar"

package() {
	mkdir -p "$pkgdir"
	cp -r "$srcdir"/payload/. "$pkgdir"/
}
