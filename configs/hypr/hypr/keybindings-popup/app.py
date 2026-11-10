#!/usr/bin/python3
"""A local GTK3 layer-shell shortcut reference. Content lives in shortcuts.json."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import sys
import tempfile

BASE = Path(__file__).resolve().parent
ACCENTS = {'lavender', 'blue', 'teal', 'peach', 'green', 'mauve'}


def load_data():
    data = json.loads((BASE / 'shortcuts.json').read_text())
    assert isinstance(data['title'], str) and isinstance(data['subtitle'], str)
    assert data['sections'], 'No shortcut sections'
    for section in data['sections']:
        assert section['accent'] in ACCENTS and section['title']
        for entry in section['entries']:
            assert entry['keys'].strip() and entry['action'].strip()
    return data


def matches(entry, title, query):
    words = query.casefold().split()
    text = (entry['keys'] + ' ' + entry['action'] + ' ' + title).casefold()
    return all(word in text for word in words)


def run(data, windowed=False, smoke=False):
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_version('Gdk', '3.0')
    gi.require_version('GtkLayerShell', '0.1')
    from gi.repository import Gdk, GLib, Gtk, GtkLayerShell

    if not Gtk.init_check([])[0]:
        raise RuntimeError('No graphical display available; run from your Wayland desktop.')
    if not windowed and not GtkLayerShell.is_supported():
        raise RuntimeError('The compositor does not support GTK Layer Shell.')

    provider = Gtk.CssProvider()
    provider.load_from_path(str(BASE / 'style.css'))
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), provider,
                                             Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    window = Gtk.Window(title=data['title'])
    window.set_wmclass('nvim-keybindings', 'NvimKeybindings')
    window.set_decorated(False)
    window.set_app_paintable(True)
    visual = window.get_screen().get_rgba_visual()
    if visual:
        window.set_visual(visual)
    display = Gdk.Display.get_default()
    seat = display.get_default_seat()
    pointer = seat.get_pointer() if seat else None
    monitor = display.get_monitor_at_point(*pointer.get_position()[1:]) if pointer else display.get_primary_monitor()
    monitor = monitor or display.get_monitor(0)
    area = monitor.get_geometry()
    if not windowed:
        GtkLayerShell.init_for_window(window)
        GtkLayerShell.set_namespace(window, 'nvim-keybindings')
        GtkLayerShell.set_monitor(window, monitor)
        GtkLayerShell.set_layer(window, GtkLayerShell.Layer.OVERLAY)
        GtkLayerShell.set_keyboard_mode(window, GtkLayerShell.KeyboardMode.EXCLUSIVE)
        GtkLayerShell.set_exclusive_zone(window, 0)
        for edge in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.BOTTOM,
                     GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT):
            GtkLayerShell.set_anchor(window, edge, True)
    else:
        window.set_position(Gtk.WindowPosition.CENTER)
        window.set_default_size(min(area.width - 48, 1200), min(area.height - 64, 850))

    backdrop = Gtk.EventBox(name='backdrop')
    window.add(backdrop)
    sheet = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18, name='sheet')
    sheet.set_halign(Gtk.Align.CENTER)
    sheet.set_valign(Gtk.Align.CENTER)
    sheet.set_margin_top(24)
    sheet.set_margin_bottom(24)
    width = max(320, min(area.width - 80, 1180))
    sheet.set_size_request(width, -1)
    backdrop.add(sheet)

    def label(text, name=None):
        item = Gtk.Label(label=text, xalign=0)
        if name:
            item.set_name(name)
        return item

    heading = Gtk.Box(spacing=16)
    title_group = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    title_group.pack_start(label('WORKSPACE REFERENCE', 'eyebrow'), False, False, 0)
    title_group.pack_start(label(data['title'], 'title'), False, False, 0)
    title_group.pack_start(label(data['subtitle'], 'subtitle'), False, False, 0)
    heading.pack_start(title_group, True, True, 0)
    close = Gtk.Button(label='×', name='close')
    close.set_valign(Gtk.Align.START)
    close.set_tooltip_text('Close (Escape)')
    close.get_accessible().set_name('Close shortcut reference')
    heading.pack_end(close, False, False, 0)
    sheet.pack_start(heading, False, False, 0)
    search = Gtk.SearchEntry(name='search', placeholder_text='Search shortcuts, actions, or sections…')
    search.get_accessible().set_name('Search shortcuts')
    sheet.pack_start(search, False, False, 0)
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    scroll.set_min_content_height(max(180, min(area.height - 340, 560)))
    scroll.set_max_content_height(max(180, min(area.height - 340, 560)))
    scroll.set_propagate_natural_height(True)
    sheet.pack_start(scroll, True, True, 0)
    content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    scroll.add(content)
    columns = Gtk.Box(spacing=14, homogeneous=True)
    content.pack_start(columns, False, False, 0)
    ncolumns = 3 if width >= 1050 else 2 if width >= 700 else 1
    lanes = [Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14) for _ in range(ncolumns)]
    for lane in lanes:
        columns.pack_start(lane, True, True, 0)
    sections = []
    # Balance section heights while preserving the source order within each lane.
    sizes = [0] * ncolumns
    for section in data['sections']:
        index = min(range(ncolumns), key=lambda i: sizes[i])
        sizes[index] += len(section['entries']) + 3
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7, name='section')
        title = label(section['title'])
        title.get_style_context().add_class('section-title')
        title.get_style_context().add_class(section['accent'])
        card.pack_start(title, False, False, 0)
        rows = []
        for entry in section['entries']:
            row = Gtk.Box(spacing=10)
            action = label(entry['action'])
            action.set_line_wrap(True)
            action.set_max_width_chars(23)
            action.get_style_context().add_class('action')
            key = label(entry['keys'])
            key.get_style_context().add_class('keycap')
            key.set_valign(Gtk.Align.CENTER)
            row.pack_start(action, True, True, 0)
            row.pack_end(key, False, False, 0)
            card.pack_start(row, False, False, 0)
            rows.append((row, entry))
        lanes[index].pack_start(card, False, False, 0)
        sections.append((card, section['title'], rows))
    empty = label('No matching shortcuts. Try another search.', 'empty')
    content.pack_start(empty, False, False, 0)
    footer = Gtk.Box()
    footer.pack_start(label('SPACE is the Neovim leader  ·  Shortcut case matters', 'footer'), True, True, 0)
    count = label('', 'count')
    footer.pack_end(count, False, False, 0)
    sheet.pack_start(footer, False, False, 0)
    sheet.pack_start(label('Esc to close   ·   Click outside to dismiss   ·   Scroll for more', 'footer'), False, False, 0)

    def update(*_):
        visible = 0
        for card, title, rows in sections:
            found = 0
            for row, entry in rows:
                show = matches(entry, title, search.get_text())
                row.set_visible(show)
                found += show
            card.set_visible(found > 0)
            visible += found
        empty.set_visible(visible == 0)
        count.set_text(f'{visible} shortcuts')
        scroll.get_vadjustment().set_value(0)

    def dismiss(*_):
        window.destroy()

    def keypress(_, event):
        if event.keyval == Gdk.KEY_Escape:
            dismiss()
            return True
        return False

    def outside(_, event):
        translated = sheet.translate_coordinates(backdrop, 0, 0)
        if translated:
            x, y = translated
            # Child widgets (entry/scrollbar) may own a different Gdk.Window.
            origin = event.window.get_origin()
            outer_origin = backdrop.get_window().get_origin()
            ex = event.x + origin[-2] - outer_origin[-2]
            ey = event.y + origin[-1] - outer_origin[-1]
            if not (x <= ex < x + sheet.get_allocated_width()
                    and y <= ey < y + sheet.get_allocated_height()):
                dismiss()
                return True
        return False

    backdrop.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
    backdrop.connect('button-press-event', outside)
    window.connect('key-press-event', keypress)
    window.connect('destroy', Gtk.main_quit)
    close.connect('clicked', dismiss)
    search.connect('search-changed', update)
    window.show_all()
    update()
    search.grab_focus()
    smoke_errors = []
    if smoke:
        def verify_widgets():
            try:
                search.set_text('breakpoint')
                update()
                assert sum(row.get_visible() for _, _, rows in sections for row, _ in rows) == 2
                search.set_text('no-match-987654')
                update()
                assert empty.get_visible()
                search.set_text('')
                update()
            except Exception as error:
                smoke_errors.append(str(error))
            finally:
                dismiss()
            return False
        GLib.timeout_add(250, verify_widgets)
    Gtk.main()
    if smoke_errors:
        raise AssertionError('; '.join(smoke_errors))
    if smoke:
        print('GTK smoke test passed: render, filtering, empty state, close')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--validate', action='store_true')
    parser.add_argument('--windowed', action='store_true', help='Use a normal window for testing')
    parser.add_argument('--smoke-test', action='store_true')
    args = parser.parse_args()
    data = load_data()
    if args.validate:
        assert matches({'keys': 'Space db', 'action': 'Toggle breakpoint'}, 'Debug', 'debug break')
        assert not matches({'keys': 'Space ff', 'action': 'Find files'}, 'Find', 'pytest')
        print(f"Valid: {len(data['sections'])} sections, "
              f"{sum(len(s['entries']) for s in data['sections'])} shortcuts")
        return 0
    flags = os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW
    fd = os.open(Path(tempfile.gettempdir()) / f'nvim-keybindings-{os.getuid()}.lock', flags, 0o600)
    with os.fdopen(fd, 'w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0
        run(data, args.windowed, args.smoke_test)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RuntimeError, ImportError, ValueError, KeyError, AssertionError) as error:
        print(f'Keybindings popup: {error}', file=sys.stderr)
        sys.exit(1)
