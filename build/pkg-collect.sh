#!/bin/sh
# Collect the hand-installed hardware support files (no secrets, no debug settings) into /tmp/payload.tar
set -e
k=$(uname -r)
rm -rf /tmp/payload /tmp/payload.tar; mkdir -p /tmp/payload
add() { mkdir -p /tmp/payload/$(dirname "$2"); cp "$1" /tmp/payload/"$2"; chmod 644 /tmp/payload/"$2"; }
for m in novatek-nvt-ts panel-nokia-nd1-nt35521s q6afe snd-soc-tfa989x; do add /usr/lib/modules/$k/updates/$m.ko usr/lib/modules/$k/updates/$m.ko; done
add /boot/dtbs/qcom/msm8937-nokia-nd1.dtb boot/dtbs/qcom/msm8937-nokia-nd1.dtb
for f in /usr/share/alsa/ucm2/Nokia/nd1/HiFi.conf /usr/share/alsa/ucm2/conf.d/nokia-nd1/nokia-nd1.conf \
  /etc/kernel-cmdline.d/90-nokia-nd1.conf /etc/kernel-cmdline.d/20-plymouth.conf /etc/modules-load.d/nokia-nd1.conf \
  /etc/NetworkManager/conf.d/90-nokia-nd1-wifi.conf /etc/dconf/db/local.d/90-nokia-nd1 /etc/dconf/db/local.d/91-nokia-nd1-input; do add $f ${f#/}; done
# navigation keys (Goodix sensor); the firmware blobs are the vendor's: this package is for this phone only
for f in gf.py gfstart.py gfkeys.py fw10.bin cfg10.bin; do add /usr/lib/nokia-nd1-keys/$f usr/lib/nokia-nd1-keys/$f; done
add /usr/lib/systemd/system/nokia-nd1-keys.service usr/lib/systemd/system/nokia-nd1-keys.service
add /usr/lib/systemd/system-sleep/nokia-nd1-keys usr/lib/systemd/system-sleep/nokia-nd1-keys
chmod 755 /tmp/payload/usr/lib/systemd/system-sleep/nokia-nd1-keys
mkdir -p /tmp/payload/usr/lib/systemd/system/multi-user.target.wants
ln -s ../nokia-nd1-keys.service /tmp/payload/usr/lib/systemd/system/multi-user.target.wants/nokia-nd1-keys.service
add /etc/dconf/db/local.d/92-nokia-nd1-keys etc/dconf/db/local.d/92-nokia-nd1-keys
# r3: fingerprint service and lock screen PIN, from /tmp/r3 (the files of build/pkg/r3)
R=/tmp/r3
put() { mkdir -p /tmp/payload/$(dirname "$2"); cp "$R/$1" "/tmp/payload/$2"; chmod ${3:-644} "/tmp/payload/$2"; }
L=usr/lib/nokia-nd1-keys
for f in sensord.py gfsensor.py gfspi.py matcher.py haptic.py; do put $f $L/$f; done
put run $L/run 755; put sensor-load $L/sensor-load 755
put nd1_spigpio.ko usr/lib/modules/$k/updates/nd1_spigpio.ko
put nokia-nd1-keys.service usr/lib/systemd/system/nokia-nd1-keys.service
put sleep-hook usr/lib/systemd/system-sleep/nokia-nd1-keys 755
put nd1-spidev.conf etc/modprobe.d/nd1-spidev.conf
put net.reactivated.Fprint.conf etc/dbus-1/system.d/net.reactivated.Fprint.conf
put ru.nd1.finger.policy usr/share/polkit-1/actions/ru.nd1.finger.policy
put ru.nd1.pin.policy usr/share/polkit-1/actions/ru.nd1.pin.policy
put org.gnome.login-screen.gschema.xml usr/share/glib-2.0/schemas/org.gnome.login-screen.gschema.xml
put nd1-pin usr/sbin/nd1-pin 755
put pinstore.py usr/lib/nd1-pin/pinstore.py
for f in nd1-pin-check nd1-pin-server nd1-pin-set; do put $f usr/libexec/$f 755; done
put nd1-pin.socket usr/lib/systemd/system/nd1-pin.socket
put nd1-pin@.service usr/lib/systemd/system/nd1-pin@.service
mkdir -p /tmp/payload/usr/lib/systemd/system/sockets.target.wants
ln -s ../nd1-pin.socket /tmp/payload/usr/lib/systemd/system/sockets.target.wants/nd1-pin.socket
put phosh.pam etc/pam.d/phosh
put greetd.pam etc/pam.d/greetd
# r4: cameras, from /tmp/r4
R=/tmp/r4
for m in nd1_s5k4h8 nd1_imx258 nd1_camov; do put $m.ko usr/lib/modules/$k/updates/$m.ko; done
put load usr/lib/nd1-camera/load 755; put pipe.sh usr/lib/nd1-camera/pipe.sh
put nokia-nd1-camera.service usr/lib/systemd/system/nokia-nd1-camera.service
ln -s ../nokia-nd1-camera.service /tmp/payload/usr/lib/systemd/system/multi-user.target.wants/nokia-nd1-camera.service
find /tmp/payload -type d -exec chmod 755 {} +
tar -C /tmp -cf /tmp/payload.tar --owner=0 --group=0 payload
chmod 644 /tmp/payload.tar
tar -tvf /tmp/payload.tar | grep -v '/$' | awk '{print $3, $NF}'
