#!/bin/bash
# Build one out-of-tree module (directory /root/nd1/$1) with the phone's toolchain; output build/<name>.ko
set -e
n=$1
C=/root/.local/var/pmbootstrap/chroot_native
rm -rf $C/home/pmos/kb/$n && mkdir -p $C/home/pmos/kb/$n
cp /root/nd1/$n/*.c /root/nd1/$n/Makefile $C/home/pmos/kb/$n/
cat > $C/home/pmos/kb/mod-$n.sh <<EOF
set -e
cd /home/pmos/kb/linux
make ARCH=arm64 LLVM=1 LOCALVERSION= M=/home/pmos/kb/$n KBUILD_MODPOST_WARN=1 modules > ../mod-$n.log 2>&1 || { tail -30 ../mod-$n.log; exit 1; }
llvm-strip --strip-debug /home/pmos/kb/$n/*.ko
strings /home/pmos/kb/$n/*.ko | grep -E '^vermagic|tfa9891'
EOF
python3 /root/pmbootstrap/pmbootstrap.py --as-root chroot -- sh /home/pmos/kb/mod-$n.sh
cp $C/home/pmos/kb/$n/*.ko /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/
