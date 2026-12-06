#!/bin/bash
# Rebuild the patched touch module with the same toolchain family as the phone kernel (Alpine clang + kCFI).
set -e
pmb="python3 /root/pmbootstrap/pmbootstrap.py --as-root"
C=/root/.local/var/pmbootstrap/chroot_native
$pmb chroot -- apk add -q clang llvm lld make flex bison openssl-dev elfutils-dev bc pahole bash perl python3 gawk findutils diffutils linux-headers musl-dev gcc zstd
mkdir -p $C/home/pmos/kb
if [ ! -d $C/home/pmos/kb/linux ]; then
  git -C /root/src/linux archive --prefix=linux/ HEAD | tar -x -C $C/home/pmos/kb
fi
cp /root/nd1/phone.config $C/home/pmos/kb/linux/.config
rm -rf $C/home/pmos/kb/nvt && mkdir -p $C/home/pmos/kb/nvt
cp /root/nd1/nvt/novatek-nvt-ts.c /root/nd1/nvt/Makefile $C/home/pmos/kb/nvt/
cat > $C/home/pmos/kb/build.sh <<'EOF'
set -e
cd /home/pmos/kb/linux
M="make ARCH=arm64 LLVM=1 LOCALVERSION="
$M olddefconfig >/dev/null
$M -j$(nproc) modules_prepare > ../prepare.log 2>&1 || { tail -30 ../prepare.log; exit 1; }
echo "release: $(cat include/config/kernel.release)"
grep -E '^CONFIG_(CFI=|SHADOW_CALL_STACK|DEBUG_INFO_BTF_MODULES|CC_VERSION_TEXT)' .config
$M M=/home/pmos/kb/nvt KBUILD_MODPOST_WARN=1 modules > ../build.log 2>&1 || { tail -30 ../build.log; exit 1; }
llvm-strip --strip-debug /home/pmos/kb/nvt/novatek-nvt-ts.ko
strings /home/pmos/kb/nvt/novatek-nvt-ts.ko | grep -E '^vermagic|nd1'
llvm-readelf -S /home/pmos/kb/nvt/novatek-nvt-ts.ko | grep -A1 this_module
EOF
$pmb chroot -- sh /home/pmos/kb/build.sh
cp $C/home/pmos/kb/nvt/novatek-nvt-ts.ko /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/
