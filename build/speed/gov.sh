# root: app start with the stock frequency control and with faster alternatives; everything is restored
set_all() { for p in /sys/devices/system/cpu/cpufreq/policy*; do eval "$1"; done; }
restore() { set_all 'echo schedutil > $p/scaling_governor; cat $p/cpuinfo_min_freq > $p/scaling_min_freq; [ -f /tmp/rl.$(basename $p) ] && cat /tmp/rl.$(basename $p) > $p/schedutil/rate_limit_us'; }
trap restore EXIT
set_all 'echo "$(basename $p) governor $(cat $p/scaling_governor) min $(cat $p/scaling_min_freq) rate_limit $(cat $p/schedutil/rate_limit_us)"; cp $p/schedutil/rate_limit_us /tmp/rl.$(basename $p)'
t() { su user -s /bin/sh -c 'export XDG_RUNTIME_DIR=/run/user/10000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/10000/bus; export WAYLAND_DISPLAY=$(ls $XDG_RUNTIME_DIR | grep -m1 -E "^wayland-[0-9]+$"); for i in 1 2 3; do python3 -I /tmp/t.py '"$1"' cairo; sleep 3; done' | awk -v l="$2" '{s+=$(NF-1); n++} END {if(n) printf "%-34s %.2f s\n", l, s/n; else print l, "failed"}'; }
for app in gnome-calculator gnome-control-center; do
  t $app "$app, as now"
  set_all 'echo performance > $p/scaling_governor'; t $app "$app, always full speed"; restore
done
echo "-- boot chain"; systemd-analyze critical-chain graphical.target 2>/dev/null | head -14
