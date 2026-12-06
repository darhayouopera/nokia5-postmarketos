#!/usr/bin/env python3
"""Close the top panel with an upward swipe anywhere below the quick settings."""
p = 'src/settings.c'
t = open(p).read()
def once(old, new):
    global t
    assert t.count(old) == 1, old
    t = t.replace(old, new)

once('  gint       drag_handle_offset;\n', '''  gint       drag_handle_offset;
  GtkGesture *close_swipe;
  gboolean    close_swipe_claimed;
''')

once('static void\nphosh_settings_constructed (GObject *object)', '''#define CLOSE_SWIPE_CLAIM     8  /* px before the gesture takes over */
#define CLOSE_SWIPE_DISTANCE 60  /* px upwards needed to close */

static void
on_close_swipe_begin (PhoshSettings *self, double x, double y, GtkGesture *gesture)
{
  GtkAdjustment *adj;
  int qs_y = 0;

  self->close_swipe_claimed = FALSE;

  /* Only below the quick settings: sliders and status pages keep their own gestures */
  if (!gtk_widget_translate_coordinates (self->quick_settings, GTK_WIDGET (self),
                                         0, 0, NULL, &qs_y) ||
      y < qs_y + gtk_widget_get_allocated_height (self->quick_settings)) {
    gtk_gesture_set_state (gesture, GTK_EVENT_SEQUENCE_DENIED);
    return;
  }

  /* As long as there is something left to scroll, scrolling wins */
  adj = gtk_scrolled_window_get_vadjustment (GTK_SCROLLED_WINDOW (self->scrolled_window));
  if (gtk_adjustment_get_value (adj) <
      gtk_adjustment_get_upper (adj) - gtk_adjustment_get_page_size (adj) - 1.0)
    gtk_gesture_set_state (gesture, GTK_EVENT_SEQUENCE_DENIED);
}


static void
on_close_swipe_update (PhoshSettings *self, double dx, double dy, GtkGesture *gesture)
{
  if (self->close_swipe_claimed || MAX (ABS (dx), ABS (dy)) < CLOSE_SWIPE_CLAIM)
    return;

  if (dy < 0 && -dy > 1.5 * ABS (dx)) {
    self->close_swipe_claimed = TRUE;
    gtk_gesture_set_state (gesture, GTK_EVENT_SEQUENCE_CLAIMED);
  } else {
    gtk_gesture_set_state (gesture, GTK_EVENT_SEQUENCE_DENIED);
  }
}


static void
on_close_swipe_end (PhoshSettings *self, double dx, double dy, GtkGesture *gesture)
{
  if (!self->close_swipe_claimed)
    return;

  self->close_swipe_claimed = FALSE;
  if (dy <= -CLOSE_SWIPE_DISTANCE)
    g_signal_emit (self, signals[SETTING_DONE], 0);
}


static void
setup_close_swipe (PhoshSettings *self)
{
  self->close_swipe = gtk_gesture_drag_new (GTK_WIDGET (self));
  gtk_event_controller_set_propagation_phase (GTK_EVENT_CONTROLLER (self->close_swipe),
                                              GTK_PHASE_CAPTURE);
  g_signal_connect_swapped (self->close_swipe, "drag-begin",
                            G_CALLBACK (on_close_swipe_begin), self);
  g_signal_connect_swapped (self->close_swipe, "drag-update",
                            G_CALLBACK (on_close_swipe_update), self);
  g_signal_connect_swapped (self->close_swipe, "drag-end",
                            G_CALLBACK (on_close_swipe_end), self);
}


static void
phosh_settings_constructed (GObject *object)''')

once('  setup_torch (self);\n', '  setup_torch (self);\n  setup_close_swipe (self);\n')

# release the gesture together with the widget
import re
m = re.search(r'\nphosh_settings_dispose \(GObject \*object\)\n\{\n.*?PhoshSettings \*self = PHOSH_SETTINGS \(object\);\n', t, re.S)
assert m
t = t[:m.end()] + '\n  g_clear_object (&self->close_swipe);\n' + t[m.end():]
open(p, 'w').write(t)
print('patched')
