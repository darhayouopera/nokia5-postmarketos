cd /root/.local/var/pmbootstrap/cache_git/pmaports && git log -1 --oneline; find . -type d -name phosh | head; 
d=$(dirname $(grep -l "^pkgname=phosh$" $(find . -path "*phosh/APKBUILD") | grep systemd | head -1)); echo DIR $d; cat $d/APKBUILD; ls $d
cd /root/phosh-src/phosh; sed -n 354,380p src/settings.c; grep -n "SETTING_DONE\|setting-done\|setting_done" src/settings.c src/top-panel.c src/ui/top-panel.ui
