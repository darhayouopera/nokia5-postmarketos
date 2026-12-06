cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build
python3 st4.py gf_probe | sed -n '/input_allocate_device/,/input_register_device/p'
python3 st4.py gf_ioctl | sed -n '/__arch_copy_from_user/,$p' | head -110 | tail -60
mkdir -p /mnt/stocksys; head -c 4 /mnt/d/Nokia5-backup-20261204/system.img | od -An -tx1
mount -o ro,loop,noload /mnt/d/Nokia5-backup-20261204/system.img /mnt/stocksys && {
 cd /mnt/stocksys; ls usr/keylayout usr/idc; for f in usr/keylayout/gpio-keys.kl usr/keylayout/*goodix* usr/keylayout/*gf* usr/keylayout/NVT* usr/keylayout/ft5* usr/keylayout/synaptics*; do [ -f $f ] && { echo "== $f"; grep -v '^#' $f; }; done
 grep -rlaE "NVTCapacitive|goodix_fp" etc vendor/etc vendor/lib64/hw lib64/hw vendor/bin bin 2>/dev/null | head -20; cd /; umount /mnt/stocksys; }
