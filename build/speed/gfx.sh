# root: graphics settings and how fast applications start
export XDG_RUNTIME_DIR=/run/user/10000
echo "gpu freqs: $(cat /sys/class/devfreq/1c00000.gpu/available_frequencies) | cur $(cat /sys/class/devfreq/1c00000.gpu/cur_freq) max $(cat /sys/class/devfreq/1c00000.gpu/max_freq) polling $(cat /sys/class/devfreq/1c00000.gpu/polling_interval)"
for z in /sys/class/thermal/thermal_zone*; do echo -n "$(cat $z/type)=$(($(cat $z/temp 2>/dev/null || echo 0)/1000)) "; done 2>/dev/null | cut -c1-300; echo
powerprofilesctl list 2>/dev/null | head -20
apk list -I 2>/dev/null | grep -E "^(gtk4.0|mesa|mesa-vulkan[a-z-]*|vulkan-loader|phosh|phoc|libadwaita)-[0-9]" | cut -d" " -f1 | tr '\n' ' '; echo
ls /usr/share/vulkan/icd.d/ 2>/dev/null | tr '\n' ' '; echo
P=$(pgrep -x phosh | head -1); cat /proc/$P/environ 2>/dev/null | tr '\0' '\n' | grep -E "GSK|GDK|MESA|WLR|LIBGL" 
echo "phosh gpu libs: $(grep -oE '(libvulkan[a-z_]*\.so|libgallium[^ ]*\.so)' /proc/$P/maps | sort -u | tr '\n' ' ')"
