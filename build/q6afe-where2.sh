#!/bin/sh
k=$(uname -r)
find / -xdev -name 'q6afe.ko*' 2>/dev/null
echo "--- initramfs:"; ls -la /boot/initramfs*; grep -iE 'initrd|initramfs' /boot/extlinux/extlinux.conf
for d in "zcat" "zstdcat" "xzcat" "lz4cat"; do if $d /boot/initramfs >/tmp/ir.cpio 2>/dev/null; then echo "format: $d"; break; fi; done
cpio -t < /tmp/ir.cpio 2>/dev/null | grep -E 'q6afe|modules.dep$' | head; rm -f /tmp/ir.cpio
echo "--- loaded: $(cat /sys/module/q6afe/srcversion)"
modinfo -n q6afe; modprobe --show-depends q6afe
