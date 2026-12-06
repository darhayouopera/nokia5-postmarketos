cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build; python3 st7.py
strings -n 5 /root/stockk/Image-boot-full | grep -iE "sx9|capsense|touch.?key|cap.?sensor|a96|abov|cy8c|tma[0-9]|mbr3|focal|ft5|nd1.*key|back.*key|recent" | head -40
python3 st4.py gf_probe | grep -B3 "set_bit"
