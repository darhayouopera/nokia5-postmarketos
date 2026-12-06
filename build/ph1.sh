mkdir -p /root/phosh-src; cd /root/phosh-src
[ -d phosh ] || git clone -q --depth 1 --branch v0.59.0 https://gitlab.gnome.org/World/Phosh/phosh.git 2>&1 | tail -3
cd phosh && git log -1 --oneline && ls src/top-panel* src/drag-surface* src/settings.* src/ui/top-panel.ui
grep -nE "drag_mode|DRAG_MODE|handle|exclusive|set_drag|dragged|drag_state" src/top-panel.c | head -80
