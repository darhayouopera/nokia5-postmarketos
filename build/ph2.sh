cd /root/phosh-src/phosh
sed -n 180,235p src/top-panel.c; sed -n 555,620p src/top-panel.c; sed -n 840,862p src/top-panel.c
grep -n -B5 -A40 "get_drag_handle_offset\|update_drag_handle_offset\|drag_handle_offset =" src/settings.c | head -120
echo ====; cat src/ui/top-panel.ui | head -150; grep -n "drag_handle\|GtkGesture\|swipe\|phosh_drag_surface_set_exclusive\|DRAG_MODE" src/drag-surface.c | head -40; cat src/drag-surface.h
