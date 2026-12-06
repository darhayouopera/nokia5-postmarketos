# root: where do memory, processor and boot time go
u() { su user -s /bin/sh -c "XDG_RUNTIME_DIR=/run/user/10000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/10000/bus $1" 2>&1; }
echo "up $(cut -d. -f1 /proc/uptime)s load $(cat /proc/loadavg)"; free -m; cat /proc/swaps; echo "swappiness $(cat /proc/sys/vm/swappiness) page-cluster $(cat /proc/sys/vm/page-cluster)"
echo "zram: $(cat /sys/block/zram0/comp_algorithm 2>/dev/null) size $(($(cat /sys/block/zram0/disksize 2>/dev/null || echo 0)/1048576))MB"
grep -E "some|full" /proc/pressure/memory /proc/pressure/cpu /proc/pressure/io | cut -c1-110
echo "-- cpu"; for p in /sys/devices/system/cpu/cpufreq/policy*; do echo "$(cat $p/affected_cpus): $(cat $p/scaling_governor) $(cat $p/scaling_min_freq)-$(cat $p/scaling_max_freq) (hw $(cat $p/cpuinfo_max_freq))"; done
echo "gpu: $(cat /sys/class/devfreq/1c00000.gpu/governor) max $(cat /sys/class/devfreq/1c00000.gpu/max_freq)"
echo "disk: $(cat /sys/block/mmcblk0/queue/scheduler) readahead $(cat /sys/block/mmcblk0/queue/read_ahead_kb)"; grep " / " /proc/mounts | cut -c1-120
echo "-- biggest processes (MB, proportional)"; for p in /proc/[0-9]*; do k=$(awk '/^Pss:/{print $2}' $p/smaps_rollup 2>/dev/null); [ -n "$k" ] && echo "$((k/1024)) $(tr '\0' ' ' < $p/cmdline | cut -c1-70)"; done | sort -rn | head -22
echo "-- cpu users (5s)"; top -b -n2 -d5 | awk '/PID +PPID/{n++} n==2' | head -8 | cut -c1-120
echo "-- boot"; systemd-analyze 2>&1 | tail -2; systemd-analyze blame 2>/dev/null | head -10
echo "-- ui"; u "gsettings get org.gnome.desktop.interface enable-animations; gsettings get org.gnome.desktop.interface scaling-factor"
echo "-- autostart"; ls /etc/xdg/autostart/ | tr '\n' ' '; echo; u "systemctl --user list-units --type=service --state=running --no-legend" | awk '{print $1}' | tr '\n' ' '; echo
systemctl list-units --type=service --state=running --no-legend | awk '{print $1}' | tr '\n' ' '; echo
