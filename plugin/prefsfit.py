"""Preferences pages wide enough for their content.

calibre's Preferences pages sit in scroll areas (the page itself, and every tab of a
ScrollingTabWidget). With the plugin's font (Adwaita Sans 11 instead of calibre's default 10)
and roomier fields, some pages need more width than calibre gives them: Look & feel needed
116 px more and cut its right-hand column off (stock calibre: 5 px). After a page is shown,
the dialog grows by the widest overflow, up to the screen's width. It never shrinks.
"""

from calibre_plugins.adwaita_for_calibre.main import debug

SCREEN_MARGIN = 48  # keep the dialog this far inside the screen's available width


def overflow(root):
    """Widest amount, in px, by which a resizable scroll area's content under `root` (itself
    included) is wider than its viewport."""
    from qt.core import QScrollArea
    worst = 0
    areas = [root] if isinstance(root, QScrollArea) else []
    for a in areas + root.findChildren(QScrollArea):
        w = a.widget()
        if w is None or not a.isVisible() or not a.widgetResizable():
            continue
        worst = max(worst, w.minimumSizeHint().width() - a.viewport().width())
    return worst


def fit(dialog):
    try:
        extra = overflow(dialog.scroll_area)
        if extra <= 0:
            return
        screen = dialog.screen()
        limit = screen.availableGeometry().width() - SCREEN_MARGIN if screen is not None else None
        width = dialog.width() + extra
        if limit is not None:
            width = min(width, max(limit, dialog.width()))
        if width > dialog.width():
            debug('preferences page needs', extra, 'px more; dialog', dialog.width(), '->', width)
            dialog.resize(width, dialog.height())
    except RuntimeError:  # dialog closed before the timer fired
        pass


def install():
    try:
        from calibre.gui2.preferences.main import Preferences
    except ImportError:
        return False
    if getattr(Preferences, '_adwaita_fit_patched', False):
        return True
    original = Preferences.show_plugin

    def show_plugin(self, plugin):
        original(self, plugin)
        from qt.core import QTimer
        QTimer.singleShot(0, lambda: fit(self))  # once the page is laid out

    Preferences.show_plugin = show_plugin
    Preferences._adwaita_fit_patched = True
    return True
