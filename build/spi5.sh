set -e
W=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/spi
D=/root/src/linux/scripts/dtc/dtc; [ -x $D ] || D=$(which dtc) || D=$(find /root/pmbootstrap /root/.local/var/pmbootstrap -name dtc -type f -perm -u+x 2>/dev/null | head -1)
echo "dtc: $D"
rm -rf /root/nd1/spi7ov; mkdir -p /root/nd1/spi7ov; tr -d '\r' < $W/nd1_spi7ov.c > /root/nd1/spi7ov/nd1_spi7ov.c; cp $W/Makefile /root/nd1/spi7ov/
tr -d '\r' < $W/nd1-spi7.dts > /tmp/nd1-spi7.dts
$D -@ -I dts -O dtb -o /tmp/nd1-spi7.dtbo /tmp/nd1-spi7.dts
$D -I dtb -O dts /tmp/nd1-spi7.dtbo | grep -nE "pinctrl-0|__local_fixups__|phandle" | head
python3 - <<'P'
b=open('/tmp/nd1-spi7.dtbo','rb').read()
open('/root/nd1/spi7ov/ov.h','w').write('static const unsigned char nd1_spi7_dtbo[] __aligned(8) = {%s};\nstatic const unsigned int nd1_spi7_dtbo_len = %d;\n'%(','.join(map(str,b)),len(b)))
P
cp /root/nd1/spi7ov/ov.h /root/nd1/spi7ov/ov.h.keep
# the module script copies *.c and Makefile only: add the header to the copy step
sed 's|cp /root/nd1/$n/\*.c /root/nd1/$n/Makefile|cp /root/nd1/$n/*.c /root/nd1/$n/*.h /root/nd1/$n/Makefile|' /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/41-module.sh | tr -d '\r' > /tmp/mod.sh
bash /tmp/mod.sh spi7ov 2>&1 | tail -8
ls -l /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/nd1_spi7ov.ko
