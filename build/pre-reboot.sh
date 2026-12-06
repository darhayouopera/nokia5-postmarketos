b=/root/nd1-boot-backup/pre-package-r3
echo "-- extlinux changes:"; diff $b/extlinux.conf /boot/extlinux/extlinux.conf && echo none
cat /boot/extlinux/extlinux.conf
ls -l $b/initramfs /boot/initramfs | awk '{print $5, $NF}'
ls -l /var/lib/nd1-finger/ | awk '{print $NF}' | tr '\n' ' '; echo
