"""The cover grid's palette in the colours the plugin draws.

calibre writes its cover-grid colour into the grid's palette (`GridView.do_set_color`): Base and
Window, plus a text colour picked by whether that colour is dark. Its light-mode default is dark
grey (#505050). The plugin's stylesheet paints the grid in libadwaita's view colour instead, but
the palette kept calibre's grey, and Qt reads the palette, not the stylesheet:

- the overlay scroll bar's thumb is a translucent white pill on a "dark" Base and a black one
  otherwise (Fusion's transient scroll bar), so in light mode it was white on white: no scroll
  bar at all (the grid's bar takes Base from the view, `QStyleHelper::backgroundColor`);
- the text under covers and the delegate's highlight colour came from the dark palette.

A background texture (calibre's Look & feel -> Cover grid) stays calibre's: it paints the texture
itself and derives the colours from it.
"""

_theme = None  # main.Theme, for the accent; None falls back to adwaita's default


def _tokens(dark):
    from calibre_plugins.adwaita_for_calibre import adwaita
    if _theme is not None:
        return _theme.tokens(dark)
    return adwaita.tokens(dark)


def apply(view):
    """Give a GridView (and its viewport) the plugin's view colours, as calibre's do_set_color
    would for that colour."""
    if getattr(view, '_texture_pixmap', None) is not None:
        return
    from qt.core import QApplication, QColor, QPalette
    dark = QApplication.instance().palette_manager.is_dark_theme
    t = _tokens(dark)
    bg, fg = QColor(t['view_bg']), QColor(t['view_fg'])
    R = QPalette.ColorRole
    pal = view.palette()
    pal.setColor(R.Base, bg)
    pal.setColor(R.Window, bg)
    pal.setColor(R.WindowText, bg)  # calibre: the frame colour
    pal.setColor(R.Text, fg)
    view.setPalette(pal)
    view.delegate.highlight_color = fg
    vp = view.viewport()
    if vp is not None:
        vp.setPalette(pal)
        vp.update()


def install(theme=None):
    global _theme
    _theme = theme
    try:
        from calibre.gui2.library.alternate_views import GridView
    except ImportError:
        return False
    if getattr(GridView, '_adwaita_patched', False):
        return True
    original = GridView.do_set_color

    def do_set_color(self):
        original(self)
        apply(self)

    GridView.do_set_color = do_set_color
    GridView._adwaita_patched = True
    return True

