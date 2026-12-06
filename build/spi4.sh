cd /root/src/linux
git log -1 --oneline; ls Module.symvers .config 2>/dev/null; ls -d /root/src/*/
grep -n "int of_overlay_fdt_apply" -A2 include/linux/of.h
S=/root/stockdt/stock-03.dts
echo "== stock: any user of QUP at 7af7000 / irq 301 (0x12d)"; grep -nE "7af7000|0x00 0x12d 0x00" $S | head
grep -nE -A6 "dma@7ac4000 \{" $S | head -12
