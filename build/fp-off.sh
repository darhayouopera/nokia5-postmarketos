c=$(gpiodetect | grep 1000000.pinctrl | cut -d" " -f1)
timeout 0.5 gpioset -c "$c" 89=0 33=0
grep -E "gpio(33|48|89) " /sys/kernel/debug/gpio
