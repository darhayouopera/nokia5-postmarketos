cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build
python3 st4.py nvt_ts_probe | grep -E "input_set|set_bit|#0x(8b|9e|66|ac|fe|244|102)\b|strh|; '|bl " | grep -vE "dev_err|printk|_mcount" | head -90
echo "=== keycap"; python3 st4.py nvt_ts_probe | sed -n '/input_allocate_device/,/input_register_device/p' | head -90
echo "=== drivers"; python3 st4.py -l "sx93[0-9]|abov|capsense|cap_?key|touch_?key|^gf_|gf318|goodix|sar_|a96t|ft_?key|keypad|gpio_keys_probe|fih.*key|keyled|button" | head -60
