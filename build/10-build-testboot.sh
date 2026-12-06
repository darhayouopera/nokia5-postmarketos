#!/bin/bash
# Compile the nd1 device tree and wrap kernel + dtb + initramfs into a boot image for a RAM-only test.
set -e
export DEBIAN_FRONTEND=noninteractive
command -v mkbootimg >/dev/null && command -v cpp >/dev/null || apt-get install -y -qq mkbootimg cpp >/dev/null
B=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build
R=/root/.local/var/pmbootstrap/chroot_rootfs_qcom-msm89x7/boot
cd /root/src/linux
python3 $B/make-nd1-dts.py
mkdir -p /root/nd1 && cd /root/nd1
cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp \
    -I /root/src/linux/include -I /root/src/linux/scripts/dtc/include-prefixes -I /root/src/linux/arch/arm64/boot/dts/qcom \
    /root/src/linux/arch/arm64/boot/dts/qcom/msm8937-nokia-nd1.dts > nd1.pp.dts
dtc -I dts -O dtb -@ -o msm8937-nokia-nd1.dtb nd1.pp.dts 2> dtc.log || { cat dtc.log; exit 1; }
grep -ci warning dtc.log || true
ls -l msm8937-nokia-nd1.dtb "$R"/vmlinuz "$R"/initramfs*
file -L "$R"/vmlinuz
if gzip -t "$R"/vmlinuz 2>/dev/null; then cp -L "$R"/vmlinuz Image.gz; else gzip -9 -c "$R"/vmlinuz > Image.gz; fi
cat Image.gz msm8937-nokia-nd1.dtb > Image.gz-dtb
uuids=$(grep -oE 'pmos_(boot|root)_uuid=[^ ]+' "$R"/extlinux/extlinux.conf | tr '\n' ' ')
# Ubuntu's mkbootimg package lacks its optional 'gki' signing module (unused here): provide an empty stub
mkdir -p stub/gki && echo 'generate_gki_certificate = None' > stub/gki/generate_gki_certificate.py && touch stub/gki/__init__.py
PYTHONPATH=$PWD/stub mkbootimg --kernel Image.gz-dtb --ramdisk "$R"/initramfs --pagesize 2048 \
    --base 0x80000000 --kernel_offset 0x00080000 --ramdisk_offset 0x02000000 --tags_offset 0x01e00000 \
    --cmdline "console=tty0 loglevel=7 PMOS_NOSPLASH pmos.debug-shell lk2nd.pass-simplefb $uuids" \
    -o testboot.img
ls -l testboot.img
cp testboot.img msm8937-nokia-nd1.dtb $B/
