#!/bin/sh
echo "installed: $(apk info -e buffyboard fbkeyboard)"; apk list --installed 2>/dev/null | grep -iE 'buffyboard|fbkeyboard|f2fs|console'
systemctl list-unit-files 2>/dev/null | grep -iE 'buffy|keyboard'; systemctl status buffyboard 2>&1 | head -12; journalctl -u buffyboard -b --no-pager 2>/dev/null | tail -8
cat /etc/buffyboard.conf /usr/share/buffyboard/*.conf 2>/dev/null | head -30
f=/usr/share/boot-deploy/boot-deploy-functions.sh
for n in get_cmdline find_all_dtbs find_dtb; do echo "--- $n"; sed -n "/^$n()/,/^}/p" $f; done
head -5 /usr/lib/kernel-cmdline.d/*.conf
