#!/usr/bin/env python3
"""Add "PIN экрана блокировки" to the Users page of GNOME Settings (nd1)."""
import sys
d = sys.argv[1] + '/panels/system/users/'
def edit(name, a, b):
    t = open(d + name, encoding='utf-8').read(); assert t.count(a) == 1, (name, a)
    open(d + name, 'w', encoding='utf-8', newline='\n').write(t.replace(a, b))

edit('cc-user-page.blp', '''          $CcListRow fingerprint_row {''', '''          $CcListRow pin_row {
            visible: false;
            title: "PIN экрана блокировки";
            activatable: true;
            show-arrow: true;
            activated => $change_pin(template);
          }

          $CcListRow fingerprint_row {''')
edit('cc-user-page.c', '    CcListRow *password_row;\n', '    CcListRow *password_row;\n    CcListRow *pin_row;\n')
edit('cc-user-page.c', 'static void\nupdate_fingerprint_row_state (', r'''/* nd1: a PIN for the lock screen only, kept apart from the password */
#define ND1_PIN_HELPER "/usr/libexec/nd1-pin-set"
#define ND1_PIN_MARK "/var/lib/nd1-pin.set"

typedef struct {
    CcUserPage *page;
    AdwDialog *dialog;
    GtkWidget *first;
    GtkWidget *second;
    GtkWidget *message;
    GtkWidget *buttons;
} Nd1Pin;

static void
nd1_pin_update_row (CcUserPage *self)
{
    gboolean visible = act_user_get_uid (self->user) == getuid () && g_file_test (ND1_PIN_HELPER, G_FILE_TEST_EXISTS);

    gtk_widget_set_visible (GTK_WIDGET (self->pin_row), visible);
    cc_list_row_set_secondary_label (self->pin_row,
                                     g_file_test (ND1_PIN_MARK, G_FILE_TEST_EXISTS) ? "Задан" : "Не задан");
}

static void
nd1_pin_free (gpointer data)
{
    Nd1Pin *pin = data;

    g_object_unref (pin->page);
    g_free (pin);
}

static void
nd1_pin_message (Nd1Pin *pin, const char *text)
{
    gtk_label_set_label (GTK_LABEL (pin->message), text);
    gtk_widget_set_visible (pin->message, TRUE);
}

static void
nd1_pin_finished (GObject *source, GAsyncResult *result, gpointer data)
{
    AdwDialog *dialog = data;
    Nd1Pin *pin = g_object_get_data (G_OBJECT (dialog), "nd1-pin");
    g_autoptr(GError) error = NULL;

    gtk_widget_set_sensitive (pin->buttons, TRUE);
    if (g_subprocess_wait_check_finish (G_SUBPROCESS (source), result, &error)) {
        nd1_pin_update_row (pin->page);
        adw_dialog_close (dialog);
    } else {
        nd1_pin_message (pin, "Не сохранено: не подтверждён пароль или произошла ошибка.");
    }
    g_object_unref (dialog);
}

static void
nd1_pin_run (Nd1Pin *pin, const char *command, const char *secret)
{
    g_autoptr(GSubprocess) process = NULL;
    g_autoptr(GError) error = NULL;
    GOutputStream *input;

    process = g_subprocess_new (G_SUBPROCESS_FLAGS_STDIN_PIPE, &error, "pkexec", ND1_PIN_HELPER, command, NULL);
    if (!process) {
        nd1_pin_message (pin, error->message);
        return;
    }
    input = g_subprocess_get_stdin_pipe (process);
    if (secret) {
        g_output_stream_write_all (input, secret, strlen (secret), NULL, NULL, NULL);
        g_output_stream_write_all (input, "\n", 1, NULL, NULL, NULL);
    }
    g_output_stream_close (input, NULL, NULL);
    gtk_widget_set_sensitive (pin->buttons, FALSE);
    g_subprocess_wait_check_async (process, NULL, nd1_pin_finished, g_object_ref (pin->dialog));
}

static void
nd1_pin_save (Nd1Pin *pin)
{
    const char *a = gtk_editable_get_text (GTK_EDITABLE (pin->first));
    const char *b = gtk_editable_get_text (GTK_EDITABLE (pin->second));
    size_t n = strlen (a);

    if (n < 4 || n > 12 || strspn (a, "0123456789") != n)
        nd1_pin_message (pin, "Нужно от 4 до 12 цифр.");
    else if (g_strcmp0 (a, b) != 0)
        nd1_pin_message (pin, "PIN не совпадает.");
    else
        nd1_pin_run (pin, "set", a);
}

static void
nd1_pin_remove (Nd1Pin *pin)
{
    nd1_pin_run (pin, "remove", NULL);
}

static GtkWidget *
nd1_pin_entry (AdwPreferencesGroup *group, const char *title)
{
    GtkWidget *row = adw_password_entry_row_new ();

    adw_preferences_row_set_title (ADW_PREFERENCES_ROW (row), title);
    adw_entry_row_set_input_purpose (ADW_ENTRY_ROW (row), GTK_INPUT_PURPOSE_PIN);
    adw_preferences_group_add (group, row);
    return row;
}

static void
change_pin (CcUserPage *self)
{
    Nd1Pin *pin = g_new0 (Nd1Pin, 1);
    GtkWidget *view = adw_toolbar_view_new ();
    GtkWidget *page = adw_preferences_page_new ();
    GtkWidget *entries = adw_preferences_group_new ();
    GtkWidget *actions = adw_preferences_group_new ();
    GtkWidget *save = gtk_button_new_with_label ("Сохранить");
    GtkWidget *remove = gtk_button_new_with_label ("Удалить PIN");

    pin->page = g_object_ref (self);
    pin->dialog = adw_dialog_new ();
    g_object_set_data_full (G_OBJECT (pin->dialog), "nd1-pin", pin, nd1_pin_free);
    adw_dialog_set_title (pin->dialog, "PIN экрана блокировки");
    adw_dialog_set_content_width (pin->dialog, 360);
    adw_dialog_set_content_height (pin->dialog, 480);

    adw_preferences_group_set_description (ADW_PREFERENCES_GROUP (entries),
        "От 4 до 12 цифр. Пароль не меняется: он по-прежнему нужен для настроек и команд администратора.");
    pin->first = nd1_pin_entry (ADW_PREFERENCES_GROUP (entries), "Новый PIN");
    pin->second = nd1_pin_entry (ADW_PREFERENCES_GROUP (entries), "Ещё раз");

    pin->message = gtk_label_new (NULL);
    gtk_label_set_wrap (GTK_LABEL (pin->message), TRUE);
    gtk_widget_add_css_class (pin->message, "error");
    gtk_widget_set_visible (pin->message, FALSE);

    pin->buttons = gtk_box_new (GTK_ORIENTATION_VERTICAL, 12);
    gtk_widget_add_css_class (save, "suggested-action");
    gtk_widget_add_css_class (save, "pill");
    gtk_widget_add_css_class (remove, "destructive-action");
    gtk_widget_add_css_class (remove, "pill");
    gtk_widget_set_visible (remove, g_file_test (ND1_PIN_MARK, G_FILE_TEST_EXISTS));
    g_signal_connect_swapped (save, "clicked", G_CALLBACK (nd1_pin_save), pin);
    g_signal_connect_swapped (remove, "clicked", G_CALLBACK (nd1_pin_remove), pin);
    gtk_box_append (GTK_BOX (pin->buttons), pin->message);
    gtk_box_append (GTK_BOX (pin->buttons), save);
    gtk_box_append (GTK_BOX (pin->buttons), remove);
    adw_preferences_group_add (ADW_PREFERENCES_GROUP (actions), pin->buttons);

    adw_preferences_page_add (ADW_PREFERENCES_PAGE (page), ADW_PREFERENCES_GROUP (entries));
    adw_preferences_page_add (ADW_PREFERENCES_PAGE (page), ADW_PREFERENCES_GROUP (actions));
    adw_toolbar_view_add_top_bar (ADW_TOOLBAR_VIEW (view), adw_header_bar_new ());
    adw_toolbar_view_set_content (ADW_TOOLBAR_VIEW (view), page);
    adw_dialog_set_child (pin->dialog, view);
    adw_dialog_present (pin->dialog, GTK_WIDGET (self));
}

static void
update_fingerprint_row_state (''')
edit('cc-user-page.c', '    gtk_widget_class_bind_template_child (widget_class, CcUserPage, password_row);\n',
     '    gtk_widget_class_bind_template_child (widget_class, CcUserPage, password_row);\n    gtk_widget_class_bind_template_child (widget_class, CcUserPage, pin_row);\n')
edit('cc-user-page.c', '    gtk_widget_class_bind_template_callback (widget_class, change_password);\n',
     '    gtk_widget_class_bind_template_callback (widget_class, change_password);\n    gtk_widget_class_bind_template_callback (widget_class, change_pin);\n')
edit('cc-user-page.c', '    cc_list_row_set_secondary_label (self->password_row, get_password_mode_text (user));\n',
     '    cc_list_row_set_secondary_label (self->password_row, get_password_mode_text (user));\n    nd1_pin_update_row (self);\n')
