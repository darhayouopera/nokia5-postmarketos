rmmod nd1_s5k4h8 2>/dev/null; dmesg -C; sync
insmod /root/camera/nd1_s5k4h8.ko & sleep 1.5
echo "-- during probe"
grep -E "gpio(8|9|26|36) " /sys/kernel/debug/gpio
grep -E "cam_front|l23|l6 " /sys/kernel/debug/regulator/regulator_summary | cut -c1-70
grep -E "gcc_camss_mclk0_clk " /sys/kernel/debug/clk/clk_summary | cut -c1-90
grep -E "pin 26 " /sys/kernel/debug/pinctrl/1000000.pinctrl/pinmux-pins | head -3
wait; sleep 5
dmesg | grep -E "diag: after|chip id|answers" | cut -c15-150
