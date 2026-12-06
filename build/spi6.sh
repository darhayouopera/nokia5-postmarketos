ls -d /root/.local/var/pmbootstrap/chroot_native/home/pmos/kb* /root/nd1/kb* 2>/dev/null; ls /root/.local/var/pmbootstrap/chroot_native/home/pmos/ 
ls /root/src/linux/Module.symvers /root/src/linux/include/config/kernel.release 2>/dev/null; cat /root/src/linux/include/config/kernel.release 2>/dev/null; which clang ld.lld; clang --version 2>/dev/null | head -1
find /root -name Module.symvers -size +10k 2>/dev/null | head
