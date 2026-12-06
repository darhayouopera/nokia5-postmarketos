#!/bin/bash
# Rebuild only the Novatek touch module, teaching it chip id 0x06 found on this Nokia 5.
set -e
export DEBIAN_FRONTEND=noninteractive
command -v aarch64-linux-gnu-gcc >/dev/null || apt-get install -y -qq gcc-aarch64-linux-gnu make flex bison libssl-dev libelf-dev bc >/dev/null
cd /root/src/linux
cfg=/root/.local/var/pmbootstrap/cache_git/pmaports/device/testing/linux-postmarketos-qcom-msm89x7/config-postmarketos-qcom-msm89x7.aarch64
cp "$cfg" .config
grep -E '^CONFIG_(LOCALVERSION=|LOCALVERSION_AUTO|MODVERSIONS|MODULE_SIG_FORCE|PREEMPT=)' .config || true
M="make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- LOCALVERSION="
$M olddefconfig >/dev/null
$M -j"$(nproc)" modules_prepare >/root/nd1/prepare.log 2>&1 || { tail -20 /root/nd1/prepare.log; exit 1; }
cat include/config/kernel.release
mkdir -p /root/nd1/nvt && cp drivers/input/touchscreen/novatek-nvt-ts.c /root/nd1/nvt/
cd /root/nd1/nvt
python3 - <<'EOF'
p='novatek-nvt-ts.c'; t=open(p).read()
def once(a,b):
    global t
    assert t.count(a)==1, a
    t=t.replace(a,b)
once('static const struct nvt_ts_i2c_chip_data nvt_nt36672a_ts_data = {',
     '/* variant reporting chip id 6, seen in the Nokia 5 (nd1) */\nstatic const struct nvt_ts_i2c_chip_data nvt_nd1_ts_data = {\n\t.chip_id = 0x06,\n};\n\nstatic const struct nvt_ts_i2c_chip_data nvt_nt36672a_ts_data = {')
once('static const struct of_device_id nvt_ts_of_match[] = {\n', 'static const struct of_device_id nvt_ts_of_match[] = {\n\t{ .compatible = "nokia,nd1-nvt-ts", .data = &nvt_nd1_ts_data },\n')
open(p,'w').write(t)
EOF
echo 'obj-m := novatek-nvt-ts.o' > Makefile
make -C /root/src/linux ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- LOCALVERSION= M=$PWD KBUILD_MODPOST_WARN=1 modules > build.log 2>&1 || { tail -30 build.log; exit 1; }
aarch64-linux-gnu-strip --strip-debug novatek-nvt-ts.ko
strings novatek-nvt-ts.ko | grep -E '^(vermagic|alias=of)'
cp novatek-nvt-ts.ko /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/
p=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/make-nd1-dts.py
sed -i 's/"novatek,nt11205-ts"/"nokia,nd1-nvt-ts"/' $p
sed 's/^#.*//' /dev/null
B=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build
python3 $B/make-nd1-dts.py
cd /root/nd1
cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp \
    -I /root/src/linux/include -I /root/src/linux/scripts/dtc/include-prefixes -I /root/src/linux/arch/arm64/boot/dts/qcom \
    /root/src/linux/arch/arm64/boot/dts/qcom/msm8937-nokia-nd1.dts > nd1.pp.dts
dtc -I dts -O dtb -@ -o msm8937-nokia-nd1.dtb nd1.pp.dts 2> dtc.log || { cat dtc.log; exit 1; }
cp msm8937-nokia-nd1.dtb $B/
