#!/bin/sh
# WSL pmos: recreate the kernel tree if needed, then build s5k4h8.ko and the overlay module nd1_camov.ko
set -e
B=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build; W=$B/camera
C=/root/.local/var/pmbootstrap/chroot_native
if [ ! -f $C/home/pmos/kb/linux/include/config/kernel.release ]; then
  cp $B/novatek-nvt-ts.ko /tmp/nvt.keep               # the tree script also rebuilds the touch driver
  tr -d '\r' < $B/18-touch-module-clang.sh > /tmp/tree.sh
  bash /tmp/tree.sh > /tmp/tree.log 2>&1 || { tail -30 /tmp/tree.log; cp /tmp/nvt.keep $B/novatek-nvt-ts.ko; exit 1; }
  cp /tmp/nvt.keep $B/novatek-nvt-ts.ko
fi
DTC=/root/src/linux/scripts/dtc/dtc; [ -x $DTC ] || DTC=$(which dtc)
mkdir -p /root/nd1/s5k4h8 /root/nd1/camov
cp $W/mod/s5k4h8.c $W/mod/Makefile /root/nd1/s5k4h8/
cp /root/src/linux/drivers/media/v4l2-core/v4l2-cci.c /root/nd1/s5k4h8/
cp $W/ov/nd1_camov.c /root/nd1/camov/; echo 'obj-m := nd1_camov.o' > /root/nd1/camov/Makefile
$DTC -@ -I dts -O dtb -o /tmp/guard.dtbo $W/ov/nd1-l22.dts
$DTC -@ -I dts -O dtb -o /tmp/cam.dtbo $W/ov/nd1-cam.dts
python3 -c "
out=''
for name in ('guard','cam'):
    b=open('/tmp/'+name+'.dtbo','rb').read()
    out+='static const unsigned char nd1_%s[] __aligned(8) = {%s};\n'%(name,','.join(map(str,b)))
open('/root/nd1/camov/ov.h','w').write(out)"
cp /root/src/linux/drivers/regulator/internal.h /root/nd1/camov/
sed 's|cp /root/nd1/$n/\*.c /root/nd1/$n/Makefile|cp /root/nd1/$n/*.[ch] /root/nd1/$n/Makefile|' $B/41-module.sh | tr -d '\r' > /tmp/mod.sh
mkdir -p /root/nd1/imx258
python3 -I $W/imx258/make.py /root/src/linux/drivers/media/i2c/imx258.c /root/nd1/imx258/nd1_imx258.c
echo 'obj-m := nd1_imx258.o
ccflags-y := -DCONFIG_V4L2_CCI=1 -DCONFIG_V4L2_CCI_I2C=1' > /root/nd1/imx258/Makefile   # cci_* come from nd1_s5k4h8
for n in s5k4h8 imx258 camov; do
  [ $n != camov ] && sed 's|\*\.\[ch\]|*.c|' /tmp/mod.sh > /tmp/mod1.sh || cp /tmp/mod.sh /tmp/mod1.sh
  bash /tmp/mod1.sh $n > /tmp/mod-$n.log 2>&1 || { tail -30 /tmp/mod-$n.log; exit 1; }
  grep -E "vermagic|WARNING" /tmp/mod-$n.log | head -4
done
mv $B/nd1_s5k4h8.ko $B/nd1_imx258.ko $B/nd1_camov.ko $W/
ls -l $W/*.ko
echo BUILD-OK
