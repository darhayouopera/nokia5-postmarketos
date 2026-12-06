#!/bin/bash
# Check the finished image and copy it next to the phone backup on D:.
R=/root/.local/var/pmbootstrap/chroot_rootfs_qcom-msm89x7
img=/root/.local/var/pmbootstrap/chroot_native/home/pmos/rootfs/qcom-msm89x7.img
cat /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/status.txt
ls -lL "$img"
echo "--- partitions"; fdisk -l "$img" 2>/dev/null
echo "--- ssh units"
find "$R/etc/systemd" "$R/usr/lib/systemd/system-preset" -iname '*ssh*' 2>/dev/null
grep -rhi ssh "$R/usr/lib/systemd/system-preset" "$R/etc/systemd/system-preset" 2>/dev/null
echo "--- dtb for nd1"; find "$R/boot" -iname '*nokia*' ; cat "$R"/boot/extlinux/extlinux.conf 2>/dev/null
echo "--- lk2nd in image"; find "$R/boot" "$R/usr/share" -iname '*lk2nd*' 2>/dev/null | head
echo "--- usb net"; grep -rh "172\.16\." "$R/usr/share/initramfs" "$R/usr/lib/NetworkManager" "$R/etc/NetworkManager" "$R/usr/share/postmarketos-mkinitfs" 2>/dev/null | head -5
mkdir -p /mnt/d/Nokia5-images
cp --sparse=never -L "$img" /mnt/d/Nokia5-images/qcom-msm89x7.img
sha256sum "$img" /mnt/d/Nokia5-images/qcom-msm89x7.img
