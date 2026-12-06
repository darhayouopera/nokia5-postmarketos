#!/bin/sh
# Power the Goodix sensor (avdd gpio33, reset gpio89) and log edges on its irq line (gpio48).
# Lines and levels come from the stock device tree. Everything is released after 90 minutes.
c=$(gpiodetect | awk '/1000000.pinctrl/{print $1; exit}')
[ -n "$c" ] || { echo "no tlmm chip"; exit 1; }
systemctl stop fp-avdd fp-rst fp-mon 2>/dev/null; systemctl reset-failed fp-avdd fp-rst fp-mon 2>/dev/null
rm -f /tmp/fp-irq.log
systemd-run -q --unit=fp-mon -p RuntimeMaxSec=5400 -p StandardOutput=file:/tmp/fp-irq.log gpiomon -c $c -e both 48
sleep 1; echo "--- power on" >>/tmp/fp-irq.note
systemd-run -q --unit=fp-avdd -p RuntimeMaxSec=5400 gpioset -c $c 33=1
sleep 1
timeout 0.3 gpioset -c $c 89=0
systemd-run -q --unit=fp-rst -p RuntimeMaxSec=5400 gpioset -c $c 89=1
sleep 3
systemctl is-active fp-mon fp-avdd fp-rst
grep -E "gpio(33|48|89) " /sys/kernel/debug/gpio
echo "edges after power-up: $(wc -l </tmp/fp-irq.log)"; head -5 /tmp/fp-irq.log
