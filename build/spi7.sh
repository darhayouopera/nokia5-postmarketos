ls -l /root/nd1/phone.config /root/nd1/nvt | head
cp /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/novatek-nvt-ts.ko /tmp/nvt.keep.ko 2>/dev/null
tr -d '\r' < /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/18-touch-module-clang.sh > /tmp/18.sh
# keep the installed touch module in build\ untouched
sed -i '/^cp \$C\/home\/pmos\/kb\/nvt\/novatek-nvt-ts.ko/d' /tmp/18.sh
bash /tmp/18.sh > /tmp/18.log 2>&1; echo "tree rc=$?"; grep -E "release|vermagic|rror" /tmp/18.log | tail -6
bash /tmp/mod.sh spi7ov > /tmp/mod.log 2>&1 || { tail -20 /tmp/mod.log; /root/nd1/true 2>/dev/null; }
grep -E "vermagic|rror|WARN" /tmp/mod.log | head; ls -l /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/nd1_spi7ov.ko
