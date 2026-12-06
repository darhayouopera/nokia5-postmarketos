set -e
W=/mnt/c/Users/Darhanelo/Desktop/Nokia5/build
D=/root/src/linux/scripts/dtc/dtc; [ -x $D ] || D=$(which dtc || find /root/.local/var/pmbootstrap -name dtc -type f -perm -u+x | head -1)
n=spigpio; mkdir -p /root/nd1/$n
tr -d '\r' < $W/spi/nd1_spigpio.c > /root/nd1/$n/nd1_spigpio.c; echo 'obj-m := nd1_spigpio.o' > /root/nd1/$n/Makefile
tr -d '\r' < $W/spi/nd1-spigpio.dts > /tmp/g.dts; $D -@ -I dts -O dtb -o /tmp/g.dtbo /tmp/g.dts 2>/dev/null
python3 -c "
b=open('/tmp/g.dtbo','rb').read()
open('/root/nd1/spigpio/ov.h','w').write('static const unsigned char nd1_dtbo[] __aligned(8) = {%s};\nstatic const unsigned int nd1_dtbo_len = %d;\n'%(','.join(map(str,b)),len(b)))"
sed 's|cp /root/nd1/$n/\*.c /root/nd1/$n/Makefile|cp /root/nd1/$n/*.c /root/nd1/$n/*.h /root/nd1/$n/Makefile|' $W/41-module.sh | tr -d '\r' > /tmp/mod.sh
bash /tmp/mod.sh $n > /tmp/mod.log 2>&1 || { tail -20 /tmp/mod.log; exit 1; }
grep vermagic /tmp/mod.log; ls -l $W/nd1_spigpio.ko
