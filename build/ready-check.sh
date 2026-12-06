#!/bin/sh
mountpoint -q /sys/kernel/debug || mount -t debugfs d /sys/kernel/debug
echo "touch debug lines on: $(grep nvt /sys/kernel/debug/dynamic_debug/control | grep -c '=p')"
ls /etc/sudoers.d/; journalctl -k -b --no-pager | grep -c ' raw '
journalctl -k -b --no-pager | grep -E 'parameters:' | tail -1 | cut -c1-180
