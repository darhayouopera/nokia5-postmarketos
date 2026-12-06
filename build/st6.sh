cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build
f=/root/stockdt/stock-03.dts
echo "== gpio keys in stock dt"; awk '/gpio_keys|gpio-keys|matrix|keypad/{p=1;n=0} p{print NR": "$0; n++; if(n>45)p=0}' $f | head -90
grep -nE "linux,code|synaptics" $f | head -30
echo "== goodix"; for fn in gf_probe gf_irq gf_ioctl; do python3 st4.py $fn | grep -E "; '|bl |mov w[0-9], #0x(66|8b|9e|ac|244|d4|1c|67|6c|69|6a)\b|====" | grep -vE "_mcount"; done
