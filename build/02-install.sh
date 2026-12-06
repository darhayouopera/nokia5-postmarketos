#!/bin/bash
# Builds the postmarketOS console image for the Nokia 5. Interactive: asks for the phone user's password.
cd /root/pmbootstrap
python3 pmbootstrap.py --as-root install --add openssh
status=$?
out=/root/.local/var/pmbootstrap/chroot_native/home/pmos/rootfs/qcom-msm89x7.img
echo
if [ $status -eq 0 ] && [ -f "$out" ]; then
    ls -l "$out"
    echo "install-ok" > /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/status.txt
    echo "=== ГОТОВО. Напишите Claude: готово ==="
else
    echo "install-failed $status" > /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/status.txt
    tail -n 60 /root/.local/var/pmbootstrap/log.txt > /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/log-tail.txt
    echo "=== ОШИБКА. Напишите Claude: ошибка ==="
fi
read -r -p "Enter - закрыть окно "
