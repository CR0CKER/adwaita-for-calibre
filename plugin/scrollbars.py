"""GNOME's overlay scroll bars, drawn by the plugin (numbers and the reason in overlay.py).

`OverlayStyle` wraps calibre's own style and takes over only QScrollBar: no arrow buttons, the bar
floats over the content (PM_ScrollView_ScrollBarOverlap), and it is drawn as libadwaita's
overlay indicator. Qt still runs the transient state machine (SH_ScrollBar_Transient stays on
in calibre's style): the option's State_On while scrolling, State_MouseOver on hover; `Fader`
turns those, and changes of position or range, into an opacity and a hover width, animated.
Everything else goes to calibre's style unchanged.
"""

from calibre_plugins.adwaita_for_calibre import overlay
from qt.core import (
    QAbstractScrollArea,
    QColor,
    QEasingCurve,
    QEvent,
    QObject,
    QPainter,
    QPalette,
    QPen,
    QProxyStyle,
    QRect,
    QRectF,
    QScrollBar,
    QStyle,
    QStyleOptionSlider,
    Qt,
    QTimer,
    QVariantAnimation,
)

CC_SCROLLBAR = QStyle.ComplexControl.CC_ScrollBar
SC = QStyle.SubControl
PM = QStyle.PixelMetric
ST = QStyle.StateFlag
FADER = 'adwaita_overlay_fader'


def _anim(parent, ms, curve, on_value):
    a = QVariantAnimation(parent)
    a.setDuration(ms)
    a.setEasingCurve(curve)
    a.valueChanged.connect(on_value)
    return a


class Fader(QObject):
    """One per scroll bar: shown on activity, held for HOLD_MS, faded out over FADE_MS; widened
    while hovered or dragged."""

    def __init__(self, bar):
        super().__init__(bar)
        self.setObjectName(FADER)
        self.bar = bar
        self.last = None
        self.opacity = 0.0
        self.expand = 0.0
        self.engaged = False  # hovered or dragged
        self.fade = _anim(self, overlay.FADE_MS, QEasingCurve.Type.OutCubic, self._set_opacity)
        self.grow = _anim(self, overlay.EXPAND_MS, QEasingCurve.Type.Linear, self._set_expand)
        self.hold = QTimer(self)
        self.hold.setSingleShot(True)
        self.hold.setInterval(overlay.HOLD_MS)
        self.hold.timeout.connect(self.maybe_hide)

    def _set_opacity(self, v):
        self.opacity = float(v)
        self.bar.update()

    def _set_expand(self, v):
        self.expand = float(v)
        self.bar.update()

    def _go(self, anim, current, target):
        if anim.state() == QVariantAnimation.State.Running and anim.endValue() == target:
            return
        anim.stop()
        if current == target:
            return
        anim.setStartValue(float(current))
        anim.setEndValue(float(target))
        anim.start()

    def wake(self):
        self._go(self.fade, self.opacity, 1.0)
        self.hold.start()

    def maybe_hide(self):
        if self.engaged:
            self.hold.start()
        else:
            self._go(self.fade, self.opacity, 0.0)

    def observe(self, opt):
        """Called from each paint of the bar with its style option."""
        key = (opt.sliderPosition, opt.minimum, opt.maximum, opt.pageStep)
        hovered = bool(opt.state & ST.State_MouseOver)
        pressed = bool(opt.state & ST.State_Sunken) and bool(opt.activeSubControls & SC.SC_ScrollBarSlider)
        scrolling = bool(opt.state & ST.State_On)
        changed = self.last is not None and key != self.last
        self.last = key
        self.engaged = hovered or pressed
        if changed or scrolling or self.engaged:
            self.wake()
        self._go(self.grow, self.expand, 1.0 if self.engaged else 0.0)


def fader_for(obj):
    if not isinstance(obj, QScrollBar):
        return None
    f = obj.findChild(QObject, FADER, Qt.FindChildOption.FindDirectChildrenOnly)
    return f if isinstance(f, Fader) else Fader(obj)


class PointerWake(QObject):
    """GTK shows a scrolled window's indicators when the pointer moves into it."""

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.Enter and isinstance(obj, QAbstractScrollArea):
            for bar in (obj.verticalScrollBar(), obj.horizontalScrollBar()):
                if bar is not None and bar.isVisible() and bar.maximum() > bar.minimum():
                    f = fader_for(bar)
                    if f is not None:
                        f.wake()
        return False


def _rgba(rgba, alpha):
    r, g, b, a = rgba
    c = QColor(r, g, b)
    c.setAlphaF(max(0.0, min(1.0, a * alpha)))
    return c


class OverlayStyle(QProxyStyle):

    def __init__(self, base):
        super().__init__(base)
        self.pointer_wake = PointerWake()

    def polish(self, arg):
        r = super().polish(arg)
        if isinstance(arg, QAbstractScrollArea):
            arg.installEventFilter(self.pointer_wake)
        return r

    def unpolish(self, arg):
        if isinstance(arg, QAbstractScrollArea):
            arg.removeEventFilter(self.pointer_wake)
        return super().unpolish(arg)

    def pixelMetric(self, metric, option=None, widget=None):
        if metric in (PM.PM_ScrollBarExtent, PM.PM_ScrollView_ScrollBarOverlap):
            return overlay.EXTENT
        if metric == PM.PM_ScrollBarSliderMin:
            return overlay.MIN_LENGTH
        return super().pixelMetric(metric, option, widget)

    def subControlRect(self, cc, opt, sc, widget=None):
        if cc != CC_SCROLLBAR or not isinstance(opt, QStyleOptionSlider):
            return super().subControlRect(cc, opt, sc, widget)
        r = opt.rect
        horizontal = opt.orientation == Qt.Orientation.Horizontal
        length = r.width() if horizontal else r.height()
        inset = overlay.END_INSET
        groove = max(0, length - 2 * inset)
        start, size = overlay.slider_span(groove, opt.minimum, opt.maximum, opt.pageStep,
                                          opt.sliderPosition, opt.upsideDown)
        if sc == SC.SC_ScrollBarGroove:
            a, b = inset, inset + groove
        elif sc == SC.SC_ScrollBarSlider:
            a, b = inset + start, inset + start + size
        elif sc == SC.SC_ScrollBarSubPage:
            a, b = inset, inset + start
        elif sc == SC.SC_ScrollBarAddPage:
            a, b = inset + start + size, inset + groove
        else:
            return QRect()
        if horizontal:
            ret = QRect(r.x() + a, r.y(), b - a, r.height())
        else:
            ret = QRect(r.x(), r.y() + a, r.width(), b - a)
        return QStyle.visualRect(opt.direction, r, ret)

    def hitTestComplexControl(self, cc, opt, pos, widget=None):
        if cc != CC_SCROLLBAR or not isinstance(opt, QStyleOptionSlider):
            return super().hitTestComplexControl(cc, opt, pos, widget)
        for sc in (SC.SC_ScrollBarSlider, SC.SC_ScrollBarSubPage, SC.SC_ScrollBarAddPage):
            if self.subControlRect(cc, opt, sc, widget).contains(pos):
                return sc
        return SC.SC_None

    def drawComplexControl(self, cc, opt, painter, widget=None):
        if cc != CC_SCROLLBAR or not isinstance(opt, QStyleOptionSlider):
            return super().drawComplexControl(cc, opt, painter, widget)
        f = fader_for(opt.styleObject if opt.styleObject is not None else widget)
        if f is not None:
            f.observe(opt)
            opacity, t = f.opacity, f.expand
        else:
            opacity, t = 1.0, 0.0
        if opacity <= 0.004 or opt.maximum <= opt.minimum:
            return
        horizontal = opt.orientation == Qt.Orientation.Horizontal
        r = opt.rect
        across = r.height() if horizontal else r.width()
        offset, width = overlay.pill(across, t)
        if not horizontal and opt.direction == Qt.LayoutDirection.RightToLeft:
            offset = across - offset - width  # the bar is on the left: hug the left edge
        groove = self.subControlRect(cc, opt, SC.SC_ScrollBarGroove, widget)
        slider = self.subControlRect(cc, opt, SC.SC_ScrollBarSlider, widget)

        def band(along):
            if horizontal:
                return QRectF(along.x(), r.y() + offset, along.width(), width)
            return QRectF(r.x() + offset, along.y(), width, along.height())

        dark = opt.palette.color(QPalette.ColorRole.Base).lightness() < 128
        c = overlay.colours(dark)
        on_slider = bool(opt.activeSubControls & SC.SC_ScrollBarSlider)
        hover = on_slider and bool(opt.state & ST.State_MouseOver)
        pressed = on_slider and bool(opt.state & ST.State_Sunken)
        radius = width / 2
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setOpacity(painter.opacity() * opacity)
        if t > 0:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(_rgba(c['fg'], overlay.TROUGH_ALPHA * t))
            painter.drawRoundedRect(band(groove), radius, radius)
        pill = band(slider)
        outline = overlay.OUTLINE_IDLE + (overlay.OUTLINE_HOVER - overlay.OUTLINE_IDLE) * t
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(_rgba(c['outline'], outline), 1))
        painter.drawRoundedRect(pill.adjusted(-0.5, -0.5, 0.5, 0.5), radius + 0.5, radius + 0.5)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_rgba(c['fg'], overlay.slider_alpha(hover, pressed)))
        painter.drawRoundedRect(pill, radius, radius)
        painter.restore()
