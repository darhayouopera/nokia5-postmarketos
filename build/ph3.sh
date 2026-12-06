cd /root/phosh-src/phosh
sed -n 100,180p src/settings.c; grep -n "drag_handle\|DragHandle\|drag-handle" src/settings.c src/ui/top-panel.ui | head -30
grep -n "quick_settings\|stack_notifications\|scrolled\|class=\"Gtk\(Box\|Stack\|ScrolledWindow\)\" id" src/ui/settings.ui | head -40
sed -n '/^drag_mode\|HANDLE/,+3p' /dev/null; ls /root/pmbootstrap 2>/dev/null | head -3; which pmbootstrap; cat /root/.config/pmbootstrap_v3.cfg 2>/dev/null | head -30; ls /root/src
