#!/bin/bash
# q6afe: the quaternary MI2S port was clocked with the tertiary bit clock. Build a fixed out-of-tree copy.
set -e
S=/root/src/linux/sound/soc/qcom/qdsp6
d=/root/nd1/q6afe
rm -rf $d && mkdir -p $d
cp $S/q6afe.c $S/q6afe.h $S/q6core.h $S/q6dsp-errno.h $d/
python3 -I - <<'EOF'
import re
p='/root/nd1/q6afe/q6afe.c'; s=open(p).read()
s,n=re.subn(r'(case AFE_PORT_ID_QUATERNARY_MI2S_RX:\n\s*case AFE_PORT_ID_QUATERNARY_MI2S_TX:\n\s*return )Q6AFE_LPASS_CLK_ID_TER_MI2S_IBIT;', r'\1Q6AFE_LPASS_CLK_ID_QUAD_MI2S_IBIT;', s)
assert n==1, n
open(p,'w').write(s)
EOF
diff $S/q6afe.c $d/q6afe.c || true
echo 'obj-m := q6afe.o' > $d/Makefile
C=/root/.local/var/pmbootstrap/chroot_native
n=q6afe
rm -rf $C/home/pmos/kb/$n && mkdir -p $C/home/pmos/kb/$n
cp $d/* $C/home/pmos/kb/$n/
cp $S/../common.h $C/home/pmos/kb/common.h   # q6afe.h includes "../common.h"
cat > $C/home/pmos/kb/mod-$n.sh <<EOF
set -e
cd /home/pmos/kb/linux
make ARCH=arm64 LLVM=1 LOCALVERSION= M=/home/pmos/kb/$n KBUILD_MODPOST_WARN=1 modules > ../mod-$n.log 2>&1 || { tail -30 ../mod-$n.log; exit 1; }
llvm-strip --strip-debug /home/pmos/kb/$n/*.ko
strings /home/pmos/kb/$n/*.ko | grep -E '^vermagic'
grep -c WARNING ../mod-$n.log || true
EOF
python3 /root/pmbootstrap/pmbootstrap.py --as-root chroot -- sh /home/pmos/kb/mod-$n.sh
cp $C/home/pmos/kb/$n/q6afe.ko /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/
