"""Geometry, colours and timing of GNOME's overlay scroll bars, without Qt so it can be unit-tested.

Qt 6.12 removed Fusion's transient scroll bar painting (qtbase 997a4378c2, also picked to 6.10
and 6.11), which the plugin had used for GNOME's thin, fading bars; calibre 9.20 bundles Qt 6.12.
scrollbars.py now draws them itself from these numbers.

Sizes are from libadwaita's stylesheet (scrollbar.overlay-indicator): a 3 px slider 4 px from the
edge, 8 px wide on a trough when hovered, at least 40 px long. Timings are GTK's
(gtkscrolledwindow.c): shown for 2 s after the last scroll, then a 1 s ease-out-cubic fade; the
hover change is libadwaita's 200 ms linear transition. The hit area stays Fusion's 14 px, which
is what the plugin's overlay bars had before, rather than GTK's 24 px.
"""

EXTENT = 14
END_INSET = 4
IDLE_WIDTH, IDLE_MARGIN = 3, 4
HOVER_WIDTH, HOVER_MARGIN = 8, 3
MIN_LENGTH = 40
HOLD_MS = 2000
FADE_MS = 1000
EXPAND_MS = 200
TROUGH_ALPHA = 0.1
OUTLINE_IDLE, OUTLINE_HOVER = 0.35, 0.6


def slider_span(groove: int, minimum: int, maximum: int, page: int, value: int,
                upside_down: bool = False) -> tuple[int, int]:
    """Start and length of the slider along a groove of `groove` px, as Qt's QCommonStyle
    computes it (page share of the range, at least MIN_LENGTH)."""
    span = maximum - minimum
    if span <= 0:
        return 0, groove
    length = groove * page // (span + page) if page > 0 else 0
    length = min(groove, max(length, MIN_LENGTH))
    room = groove - length
    value = min(max(value, minimum), maximum)
    start = round(room * (value - minimum) / span)
    if upside_down:
        start = room - start
    return start, length


def pill(extent: int, t: float) -> tuple[float, float]:
    """Offset from the bar's inner edge and width of the slider across the bar, `t` from 0
    (idle) to 1 (hovered). The slider hugs the window's edge (the bar's outer edge)."""
    width = IDLE_WIDTH + (HOVER_WIDTH - IDLE_WIDTH) * t
    margin = IDLE_MARGIN + (HOVER_MARGIN - IDLE_MARGIN) * t
    return extent - margin - width, width


def ease_out_cubic(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return 1.0 - (1.0 - t) ** 3


def colours(dark: bool) -> dict[str, tuple[int, int, int, float]]:
    """RGBA (alpha 0-1) of currentColor and --scrollbar-outline-color in libadwaita."""
    if dark:
        return {'fg': (255, 255, 255, 1.0), 'outline': (0, 0, 12, 0.95)}
    return {'fg': (0, 0, 6, 0.8), 'outline': (255, 255, 255, 1.0)}


def slider_alpha(hover: bool, pressed: bool) -> float:
    if pressed:
        return 0.6
    return 0.4 if hover else 0.2
