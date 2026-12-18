import os
import traceback

from calibre.gui2.actions import InterfaceAction
from qt.core import QApplication, QPoint, Qt, QTimer


class Shots(InterfaceAction):
    name = 'Adwaita Dev Shots'
    # Invisible action. It must be excluded from *every* location, the search bar included:
    # calibre's Toolbars & menus preferences list the remaining ones and call .replace() on
    # the name.
    action_spec = ('Adwaita Dev Shots', None, None, None)
    dont_add_to = frozenset((
        'context-menu', 'context-menu-device', 'context-menu-split', 'context-menu-cover-browser',
        'toolbar', 'toolbar-device', 'toolbar-child', 'menubar', 'menubar-device', 'searchbar',
    ))

    failures: list = []

    def check(self, ok, what):
        """Smoke assertion: printed, and remembered so the run exits non-zero (scripts/smoke.sh)."""
        print(f'SMOKE {"ok  " if ok else "FAIL"} {what}', flush=True)
        if not ok:
            self.failures.append(what)

    def genesis(self):
        self.dir = os.environ.get('ADWAITA_SHOT_DIR')
        if not self.dir:
            return
        os.makedirs(self.dir, exist_ok=True)
        self.tag = os.environ.get('ADWAITA_SHOT_TAG', 'shot')
        self.only = set(filter(None, os.environ.get('ADWAITA_SHOT_ONLY', '').split(',')))
        self.steps = [
            ('main', self.main), ('firstrun', self.firstrun), ('jobsbutton', self.jobsbutton),
            ('focus', self.focus),
            ('statusbar', self.statusbar), ('spinner', self.spinner), ('hover', self.hover),
            ('layoutmenu', self.layoutmenu), ('scrolled', self.scrolled),
            ('sidebar', self.sidebar), ('perf', self.perf),
            ('edges', self.edges), ('details', self.details), ('toggles', self.toggles),
            ('sidetoggle', self.sidetoggle), ('covertoggle', self.covertoggle), ('slide', self.slide),
            ('coverroom', self.coverroom), ('coverzoom', self.coverzoom),
            ('gridscroll', self.gridscroll), ('overlaybar', self.overlaybar), ('mdcheck', self.mdcheck),
            ('reset', self.reset),
            ('menu', self.menu),
            ('menus', self.menus), ('grid', self.grid),
            ('prefs', self.prefs), ('prefsfit', self.prefsfit),
            ('metadata', self.metadata), ('news', self.news),
            ('flip', self.flip), ('gridflip', self.gridscroll),
            ('views', self.views), ('closebtn', self.closebtn),
            ('prefcheck', self.prefcheck), ('outline', self.outline), ('winbuttons', self.winbuttons),
            ('searchheight', self.searchheight), ('switchanim', self.switchanim),
            ('configs', self.configs),
            ('headerdump', self.headerdump), ('geomdump', self.geomdump),
            ('quit', self.quit),
        ]
        QTimer.singleShot(int(os.environ.get('ADWAITA_SHOT_DELAY', '5000')), self.next)

    def next(self):
        while self.steps:
            name, fn = self.steps.pop(0)
            if self.only and name not in self.only and name != 'quit':
                continue
            try:
                fn()
            except Exception:
                traceback.print_exc()
                QTimer.singleShot(300, self.next)
            return

    def save(self, w, name):
        path = os.path.join(self.dir, f'{self.tag}-{name}.png')
        w.grab().save(path)
        print('SHOT', path, flush=True)

    def later(self, ms, fn):
        QTimer.singleShot(ms, fn)

    def scrolled(self):
        # Short window so the list scrolls; scroll half-way; both shades should show.
        self.gui.statusBar().setVisible(True)
        self.gui.resize(self.gui.width(), 620)
        av = self.gui.library_view.alternate_views

        def go():
            sb = av.current_view.verticalScrollBar()
            print('SCROLL range', sb.minimum(), sb.maximum(), flush=True)
            v = av.current_view
            ix = v.model().index(45, 1)
            v.setCurrentIndex(ix)
            v.scrollTo(ix)
            shade = self.gui._adwaita_shade
            self.later(500, lambda: (print('SCROLL now', sb.value(), shade.top.isVisible(),
                                           shade.bottom.isVisible(), flush=True),
                                     self.gui.repaint(),
                                     self.save(av.current_view, 'scrolled-view'),
                                     self.save(self.gui, 'scrolled'),
                                     print('STATUS', self.gui.status_bar.defmsg.text(), flush=True),
                                     self.next()))
        self.later(800, go)

    def details(self):
        # Book details with a long description, scrolled: text padding and the top shade.
        from calibre.gui2.book_details import BookDetails
        from qt.core import QTextBrowser
        bd = self.gui.findChild(BookDetails)
        tb = bd.findChild(QTextBrowser)
        tb.setHtml('<p>' + ' '.join(['A long description that needs to scroll.'] * 120) + '</p>')

        def shoot():
            sb = tb.verticalScrollBar()
            sb.setValue(sb.maximum() // 3)
            self.later(300, lambda: (print('DETAILS shade', tb._adwaita_shades.top.isVisible(),
                                           flush=True),
                                     self.details_extent(bd, tb),
                                     self.save(self.gui, 'details'), self.next()))
        self.later(500, shoot)

    def details_extent(self, bd, tb):
        # With the cover above the text (narrow pane), the top shade runs across the whole pane,
        # over its 12 px insets; with the cover beside the text it must stay clear of the cover.
        from qt.core import QPoint
        sh = tb._adwaita_shades.top
        sx = sh.mapTo(self.gui, QPoint(0, 0)).x()
        bx = bd.mapTo(self.gui, QPoint(0, 0)).x()
        tx = tb.mapTo(self.gui, QPoint(0, 0)).x()
        print('DETAILS extent shade', (sx, sx + sh.width()), 'pane', (bx, bx + bd.width()),
              'text', (tx, tx + tb.width()), flush=True)
        sb = tb.verticalScrollBar()
        sbx = sb.mapTo(self.gui, QPoint(0, 0)).x()
        # The scroll bar sits near the pane's edge, as the tag browser's does (6 px there; it
        # was 18 with the pane's right inset).
        gap = bx + bd.width() - (sbx + sb.width())
        self.check(gap <= 6, f'details scroll bar {gap} px from the pane edge (at most 6)')
        # The text keeps equal margins to the pane's edges (the overlay bar floats over it, as
        # everywhere).
        vp = tb.viewport()
        vleft = vp.mapTo(self.gui, QPoint(0, 0)).x()
        lm, rm = vleft - bx, bx + bd.width() - (vleft + vp.width())
        self.check(lm == rm, f'details text margins equal ({lm} | {rm})')
        from calibre.gui2.book_details import CoverView
        cv = bd.findChild(CoverView)
        if cv is not None and cv.isVisible() and cv.vertical:
            # Cover above the text: equal margins left and right of the cover.
            w = cv.current_pixmap_size.width()
            x = cv.mapTo(self.gui, QPoint(0, 0)).x() + max(cv.rect().width() - w, 0) // 2
            left, right = x - bx, bx + bd.width() - (x + w)
            self.check(abs(left - right) <= 1, f'details cover centred in the pane ({left} | {right})')
        if tx - bx < 40:
            self.check((sx, sx + sh.width()) == (bx, bx + bd.width()),
                       f'details top shade spans the pane (shade {sx}+{sh.width()}, pane {bx}+{bd.width()})')
        else:
            self.check(sx >= tx, f'details top shade stays clear of the cover beside the text ({sx} >= {tx})')

    def sidebar(self):
        # Expand everything in the tag browser so it scrolls, then scroll it a little.
        tv = self.gui.tags_view
        tv.expandAll()

        def go():
            sb = tv.verticalScrollBar()
            sb.setValue(min(sb.maximum(), 60))
            sh = tv._adwaita_shades
            self.later(500, lambda: (print('SIDEBAR range', sb.maximum(), 'value', sb.value(), 'top',
                                           sh.top.isVisible(), 'bottom', sh.bottom.isVisible(), flush=True),
                                     self.sidebar_extent(tv, sh),
                                     self.save(self.gui, 'sidebar'), self.next()))
        self.later(800, go)

    def sidebar_extent(self, tv, sh):
        # The scroll shades must run edge to edge across the pane, not just across the tree's
        # viewport (which sits inside calibre's layout margins).
        from qt.core import QPoint, QWidget

        def span(w):
            x = w.mapTo(self.gui, QPoint(0, 0)).x()
            return x, x + w.width()
        w = tv
        while w is not None and w is not self.gui:
            lay = QWidget.layout(w)
            m = lay.contentsMargins() if lay is not None else None
            print('SIDEBAR chain', type(w).__name__, w.objectName(), 'x', span(w),
                  'layout margins', (m.left(), m.top(), m.right(), m.bottom()) if m else None, flush=True)
            w = w.parentWidget()
        pane = self.gui.tb_widget if hasattr(self.gui, 'tb_widget') else tv.parentWidget()
        for name, s in (('top', sh.top), ('bottom', sh.bottom)):
            self.check(span(s) == span(pane),
                       f'tag browser {name} shade spans the pane (shade {span(s)}, pane {span(pane)})')
        hb = self.gui.search_bar
        header = hb.mapTo(self.gui, QPoint(0, hb.height())).y()
        st = sh.top.mapTo(self.gui, QPoint(0, 0)).y()
        self.check(st == header,
                   f'tag browser top shade starts at the header bar (shade {st}, header {header})')
        tb = tv.mapTo(self.gui, QPoint(0, tv.height())).y()
        sb_ = sh.bottom.mapTo(self.gui, QPoint(0, sh.bottom.height())).y()
        self.check(sb_ == tb, f'tag browser bottom shade ends on the bottom bar (shade {sb_}, tree {tb})')

    def perf(self):
        # Time cover-grid repaints with and without the plugin's card shadow, and the full
        # window (corner overlay, translucency) for comparison.
        import time

        from calibre.gui2.library.alternate_views import CoverDelegate
        av = self.gui.library_view.alternate_views
        self.gui.grid_view_button.setChecked(True)

        def run():
            vp = av.current_view.viewport()

            def t(label, w, n=20):
                QApplication.processEvents()
                st = time.perf_counter()
                for _ in range(n):
                    w.repaint()
                ms = (time.perf_counter() - st) * 1000 / n
                print(f'PERF {label}: {ms:.1f} ms/frame', flush=True)
                return ms

            budget = float(os.environ.get('SMOKE_FRAME_BUDGET_MS', '30'))
            ms = t('grid viewport, card shadow on', vp)
            self.check(ms <= budget, f'grid repaint {ms:.1f} ms <= {budget:.0f} ms budget')
            patched = CoverDelegate.paint_cover
            try:
                from calibre_plugins.adwaita_for_calibre import covers
                orig = getattr(covers, '_ORIG_COVER', None)
            except ImportError:  # plain run, without the plugin
                orig = None
            if orig is not None:
                CoverDelegate.paint_cover = orig
                t('grid viewport, card shadow off', vp)
                CoverDelegate.paint_cover = patched
            t('whole window', self.gui, 10)
            try:
                from calibre_plugins.adwaita_for_calibre import covers
                from qt.core import QPainter, QPixmap, QRect, Qt
                img = QPixmap(1200, 1200)
                img.setDevicePixelRatio(2.0)
                img.fill(Qt.GlobalColor.transparent)
                r = QRect(40, 40, 180, 270)
                for label, fn in (('key+cache lookup', lambda p: covers._card_pixmap(180, 270, 2.0)),
                                  ('paint_card', lambda p: covers.paint_card(p, r))):
                    p = QPainter(img)
                    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
                    st = time.perf_counter()
                    for _ in range(200):
                        fn(p)
                    p.end()
                    print(f'PERF {label}: {(time.perf_counter() - st) * 1000 / 200:.3f} ms/cover', flush=True)
            except ImportError:
                pass
            self.next()
        self.later(2500, run)

    def edges(self):
        # Every visible widget whose top or bottom edge lies near the header bar's bottom edge.
        from qt.core import QPoint, QWidget
        hb = self.gui.search_bar
        y = hb.mapTo(self.gui, QPoint(0, hb.height())).y()
        print('EDGE header bottom at y =', y, flush=True)
        stack = self.gui.library_view.alternate_views.stack
        stack_top = stack.mapTo(self.gui, QPoint(0, 0)).y()
        self.check(stack_top == y,
                   f'book area starts at the header bar (stack top {stack_top}, header bottom {y})')
        for w in self.gui.findChildren(QWidget):
            if not w.isVisible() or w.isWindow():
                continue
            top = w.mapTo(self.gui, QPoint(0, 0)).y()
            bottom = top + w.height()
            if 0 < w.height() <= 4 and abs(top - y) <= 1 and w.width() > 40:
                self.check(False, f'no thin strip under the header bar ({type(w).__name__} h={w.height()})')
            if abs(top - y) <= 3 or abs(bottom - y) <= 3 or (w.height() <= 4 and abs(top - y) <= 12):
                print('EDGE', type(w).__name__, w.objectName(), 'top', top, 'h', w.height(), 'w', w.width(),
                      'ss' if w.styleSheet() else '', flush=True)
        self.next()

    def sidetoggle(self):
        # The header bar's sidebar toggles: they follow the panes and hide/show them on click.
        from qt.core import QToolButton
        toggles = self.gui.search_bar.findChildren(QToolButton, 'adwaita_sidebar_toggle')
        self.check(len(toggles) == 2, f'two sidebar toggles in the header bar (found {len(toggles)})')
        stack = self.gui.library_view.alternate_views.stack
        seq = [b for b in toggles for _ in (0, 1)]  # each clicked twice: hide, show

        def step():
            if not seq:
                self.next()
                return
            b = seq.pop(0)
            before = stack.geometry().width()
            b.click()

            def report():
                t = b._adwaita_target
                self.check(b.isChecked() == t.isChecked(), f'{t.label} toggle follows the pane')
                after = stack.geometry().width()
                if t.isChecked():
                    self.check(after < before, f'{t.label} toggle shows the pane ({before} -> {after})')
                else:
                    self.check(after > before, f'{t.label} toggle hides the pane ({before} -> {after})')
                    self.save(self.gui, f'sidetoggle-{t.name}')
                step()
            self.later(500, report)
        step()

    def coverroom(self):
        # The details cover's card shadow must fit inside the cover view: its outermost pixel
        # rows and columns are pure background (a clipped shadow reaches the edge).
        from calibre.gui2.book_details import CoverView
        for cv in self.gui.findChildren(CoverView):
            if not cv.isVisible():
                continue
            img = cv.grab().toImage()
            w, h = img.width(), img.height()
            bg = img.pixel(0, 0)

            def off(px, bg=bg):  # more than 3 levels away from the background in any channel
                return any(abs(((px >> sh) & 255) - ((bg >> sh) & 255)) > 3 for sh in (0, 8, 16))
            edge = [img.pixel(x, y) for x in range(w) for y in (0, h - 1)]
            edge += [img.pixel(x, y) for y in range(h) for x in (0, w - 1)]
            bad = sum(1 for px in edge if off(px))
            self.check(bad == 0, f'details cover shadow fits its view ({bad} edge pixels not background)')
        self.next()

    def gridscroll(self):
        # The cover grid's overlay scroll bar must show while and just after scrolling, in both
        # modes. Its thumb colour follows the grid's palette Base (white pill on a "dark" Base),
        # which calibre sets to its own grid colour; in light mode that was dark grey under the
        # plugin's white grid, so nothing showed (gridcolors.py). Three ways in: a mouse wheel
        # (no scroll phases), a touchpad (ScrollBegin/Update/End) and setValue. Bar pixels = a
        # grab of the bar's rect minus the same grab with the bar hidden.
        from qt.core import QColor, QPalette, QPointF, QWheelEvent
        gui = self.gui
        av = gui.library_view.alternate_views
        av.show_view('grid')
        gui.resize(gui.width(), 700)
        grid = av.current_view
        pal = grid.palette()
        base, text = pal.color(QPalette.ColorRole.Base), pal.color(QPalette.ColorRole.Text)
        drawn = QColor(gui.grab(grid.viewport().geometry().translated(
            grid.mapTo(gui, QPoint(0, 0)))).toImage().pixel(2, 2))
        self.check(abs(drawn.lightness() - text.lightness()) > 100,
                   f'gridscroll: grid text {text.name()} contrasts with the drawn {drawn.name()}')
        self.check(abs(drawn.lightness() - base.lightness()) < 40,
                   f'gridscroll: grid palette Base {base.name()} matches the drawn {drawn.name()}')

        def bar_pixels(sb):
            if not sb.isVisible():
                return 0
            r = sb.geometry()
            r.moveTopLeft(sb.parentWidget().mapTo(gui, r.topLeft()))
            a = gui.grab(r).toImage()
            sb.hide()
            b = gui.grab(r).toImage()
            sb.show()
            return sum(1 for y in range(a.height()) for x in range(a.width())
                       if a.pixel(x, y) != b.pixel(x, y))

        def wheel(v, phase, pixel, angle):
            vp = v.viewport()
            pos = QPointF(vp.width() / 2, vp.height() / 2)
            ev = QWheelEvent(pos, QPointF(vp.mapToGlobal(pos.toPoint())), pixel, angle,
                             Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier, phase, False)
            QApplication.sendEvent(vp, ev)

        def mouse(v):
            for _ in range(3):
                wheel(v, Qt.ScrollPhase.NoScrollPhase, QPoint(0, 0), QPoint(0, -120))

        def touchpad(v):
            wheel(v, Qt.ScrollPhase.ScrollBegin, QPoint(0, 0), QPoint(0, 0))
            for _ in range(6):
                wheel(v, Qt.ScrollPhase.ScrollUpdate, QPoint(0, -40), QPoint(0, -120))
            wheel(v, Qt.ScrollPhase.ScrollEnd, QPoint(0, 0), QPoint(0, 0))

        def setvalue(v):
            sb = v.verticalScrollBar()
            sb.setValue(sb.value() + 200)

        kinds = [('mouse', mouse), ('touchpad', touchpad), ('setvalue', setvalue)]
        times = (0, 100, 300, 800)

        def run_kind():
            if not kinds:
                self.next()
                return
            name, fn = kinds.pop(0)
            v = av.current_view
            v.verticalScrollBar().setValue(0)

            def go():
                sb = v.verticalScrollBar()
                fn(v)
                seen = []

                def sample(i):
                    if i == len(times):
                        print(f'GRIDSCROLL {name} value={sb.value()} pixels={seen}', flush=True)
                        self.check(max(seen) > 50, f'gridscroll: bar visible after {name} scroll')
                        self.later(1200, run_kind)
                        return

                    def take():
                        seen.append(bar_pixels(sb))
                        if i == 0 and name == 'mouse':
                            r = v.geometry()
                            r.moveTopLeft(v.parentWidget().mapTo(gui, r.topLeft()))
                            r.setLeft(r.right() - 120)
                            gui.grab(r).save(os.path.join(self.dir, f'{self.tag}-gridscroll.png'))
                        sample(i + 1)
                    self.later(times[i] - (times[i - 1] if i else 0), take)
                sample(0)
            self.later(1500, go)
        self.later(1000, run_kind)

    def overlaybar(self):
        # GNOME's overlay scroll bar on the book list (plugin/scrollbars.py; Qt 6.12's Fusion no
        # longer draws transient bars, so without the plugin's drawing it is a 14 px classic bar
        # that takes layout space). Floats over the list, thin (3 px, 4 px from the edge) after a
        # scroll, 8 px while hovered, gone after GTK's hold + fade, back when the pointer enters.
        # Widths are measured from a grab with the bar minus one without it, in logical px; they
        # include libadwaita's 1 px outline ring on both sides of the slider (3 + 2, 8 + 2).
        from calibre_plugins.adwaita_for_calibre import overlay
        from qt.core import QEvent, QHoverEvent, QPointF, QRect, Qt
        gui = self.gui
        gui.library_view.alternate_views.show_view(None)
        gui.resize(gui.width(), 620)
        v = gui.library_view
        sb = v.verticalScrollBar()

        def bar_rect():
            r = sb.geometry()
            r.moveTopLeft(sb.parentWidget().mapTo(gui, r.topLeft()))
            return r

        def drawn():
            """(columns, right margin) of what the bar paints, logical px; (0, None) if nothing."""
            if not sb.isVisible():
                return 0, None
            r = bar_rect()
            a = gui.grab(r).toImage()
            sb.hide()
            b = gui.grab(r).toImage()
            sb.show()
            dpr = a.devicePixelRatio() or 1
            cols = [x for x in range(a.width())
                    if any(a.pixel(x, y) != b.pixel(x, y) for y in range(a.height()))]
            if not cols:
                return 0, None
            return (cols[-1] - cols[0] + 1) / dpr, (a.width() - 1 - cols[-1]) / dpr

        def crop(name):
            r = bar_rect().adjusted(-40, 0, 0, 0)
            r.setHeight(min(r.height(), 260))
            pm = gui.grab(r)
            path = os.path.join(self.dir, f'{self.tag}-overlaybar-{name}.png')
            pm.scaled(pm.width() * 2, pm.height() * 2).save(path)

        vp = v.viewport()
        bar_in_v = QRect(sb.parentWidget().mapTo(v, sb.geometry().topLeft()), sb.size())
        self.check(sb.maximum() > 0, f'overlaybar: book list scrolls (max {sb.maximum()})')
        self.check(bar_in_v.intersects(vp.geometry()),
                   f'overlaybar: bar {bar_in_v.getRect()} floats over the list {vp.geometry().getRect()}')
        self.check(sb.width() == overlay.EXTENT, f'overlaybar: hit area {sb.width()} px')

        def hover(on):
            sb.setAttribute(Qt.WidgetAttribute.WA_UnderMouse, on)
            pos = QPointF(sb.width() / 2, sb.height() / 2)
            if on:
                sb.setValue(sb.maximum() // 2)  # slider under pos
            t = QEvent.Type.HoverEnter if on else QEvent.Type.HoverLeave
            QApplication.sendEvent(sb, QHoverEvent(t, pos, pos, QPointF(-1, -1)))
            if on:
                QApplication.sendEvent(sb, QHoverEvent(QEvent.Type.HoverMove, pos, pos, pos))
            sb.update()

        def idle():
            w, m = drawn()
            print(f'OVERLAYBAR idle width={w} margin={m}', flush=True)
            crop('idle')
            self.check(w is not None and abs(w - 5) <= 1,
                       f'overlaybar: idle slider {w} px wide with its ring (3 + 2)')
            self.check(m is not None and abs(m - 3) <= 1,
                       f'overlaybar: idle ring {m} px from the edge (4 - 1)')
            hover(True)
            self.later(500, hovered)

        def hovered():
            w, m = drawn()
            print(f'OVERLAYBAR hover width={w} margin={m}', flush=True)
            crop('hover')
            self.check(w is not None and abs(w - 10) <= 1,
                       f'overlaybar: hovered bar {w} px wide with its ring (8 + 2)')
            hover(False)
            self.later(overlay.HOLD_MS + overlay.FADE_MS + 700, faded)

        def faded():
            w, _ = drawn()
            print(f'OVERLAYBAR faded width={w}', flush=True)
            gone = overlay.HOLD_MS + overlay.FADE_MS
            self.check(w == 0, f'overlaybar: bar gone {gone} ms after the last activity (drew {w} px)')
            QApplication.sendEvent(v, QEvent(QEvent.Type.Enter))
            self.later(500, entered)

        def entered():
            w, _ = drawn()
            print(f'OVERLAYBAR pointer-enter width={w}', flush=True)
            self.check(w > 0, 'overlaybar: bar shows when the pointer enters the list')
            self.later(300, self.next)

        sb.setValue(sb.maximum() // 3)
        self.later(500, idle)

    def coverzoom(self):
        # The details cover appears at its final size: no zoom-in from 0x0 on a new book or a
        # changed cover (plugin/covers.py). Checked before any timer tick could advance it.
        from calibre.gui2.book_details import CoverView
        from qt.core import QAbstractAnimation
        running = QAbstractAnimation.State.Running
        m = self.gui.library_view.model()
        for cv in self.gui.findChildren(CoverView):
            if not cv.isVisible():
                continue
            cur = cv.data.get('id')
            row = next((r for r in range(m.rowCount(None)) if m.id(r) != cur), None)
            if row is None:
                self.check(False, 'cover zoom: library has a second book')
                continue
            cv.show_data(m.get_book_display_info(row))
            end = cv.animation.endValue()
            self.check(cv.animation.state() != running and not end.isEmpty()
                       and cv.current_pixmap_size == end,
                       f'new book: cover at full size at once ({cv.current_pixmap_size} vs {end})')
            cv.update_cover(pmap=cv.pixmap)
            end = cv.animation.endValue()
            self.check(cv.animation.state() != running and cv.current_pixmap_size == end,
                       'changed cover: no zoom-in')
        self.next()

    def slide(self):
        # Pane slide (plugin/slide.py): an overlay plays the slide while the real layout is
        # already final; then it goes away and the real widgets show the end state.
        c = self.gui.layout_container
        stack = self.gui.library_view.alternate_views.stack
        if os.environ.get('SLIDE_LIST'):
            self.gui.grid_view_button.setChecked(False)
        start_w = stack.geometry().width()
        seq = [('tag_browser_button', 'tb'), ('tag_browser_button', 'tb'),
               ('book_details_button', 'bd'), ('book_details_button', 'bd')]

        def step():
            if not seq:
                self.check(stack.geometry().width() == start_w, 'book area back to its width')
                self.next()
                return
            attr, tag = seq.pop(0)
            btn = getattr(c, attr)
            btn.click()
            state = 'open' if btn.isChecked() else 'close'

            def mid():
                ov = getattr(c, '_adwaita_overlay', None)
                self.check(ov is not None and ov.isVisible(), f'{tag} {state}: slide overlay playing')
                if not os.environ.get('ADWAITA_SLIDE_TIMING'):  # a grab stalls the animation
                    self.save(self.gui, f'slide-{tag}-{state}-mid')

            def end(tries=0):
                # A screenshot mid-slide stalls the event loop; give the slide up to 2 s to end.
                gone = getattr(c, '_adwaita_overlay', None) is None
                if not gone and tries < 15:
                    self.later(100, lambda: end(tries + 1))
                    return
                self.check(gone, f'{tag} {state}: overlay gone')
                step()
            self.later(int(os.environ.get('SLIDE_MID_MS') or 90), mid)
            self.later(500, end)
        step()

    def covertoggle(self):
        # The header bar's cover-browser toggle follows calibre's button and shows/hides the strip.
        from qt.core import QToolButton
        b = self.gui.search_bar.findChild(QToolButton, 'adwaita_cover_toggle')
        self.check(b is not None, 'cover browser toggle in the header bar')
        if b is None:
            self.next()
            return
        cb = self.gui.layout_container.cover_browser
        start = b.isChecked()
        b.click()

        def after_first():
            self.check(b.isChecked() != start and b.isChecked() == b._adwaita_target.isChecked(),
                       'cover browser toggle follows the strip')
            shown = 'shown' if b.isChecked() else 'hidden'
            self.check(cb.isVisible() == b.isChecked(), f'cover browser {shown}')
            if b.isChecked():
                from calibre_plugins.adwaita_for_calibre import panes
                from qt.core import QWidget
                pad = self.gui.layout_container.findChild(QWidget, 'adwaita_cover_browser_pad')
                self.check(cb.y() == panes.COVER_BROWSER_GAP and pad is not None and pad.isVisible()
                           and pad.y() == 0 and pad.height() == cb.y(),
                           f'cover browser padded {panes.COVER_BROWSER_GAP}px at the top (black pad)')
                self.save(self.gui, 'covertoggle-on')
            b.click()
            self.later(500, lambda: (self.check(b.isChecked() == start and cb.isVisible() == start,
                                                'cover browser back to its state'), self.next()))
        self.later(700, after_first)

    def toggles(self):
        # Hide and re-show panes through calibre's own layout buttons; report geometry.
        buttons = {b.label: b for b in getattr(self.gui, 'layout_buttons', [])}
        names = [n for n in ('Tag browser', 'Book details', 'Cover browser') if n in buttons]
        seq = [(n, v) for n in names for v in (not buttons[n].isChecked(), buttons[n].isChecked())]
        # Baseline width of the book area before any pane is toggled.
        self._toggle_base = self.gui.library_view.alternate_views.stack.geometry().width()

        def step():
            if not seq:
                self.next()
                return
            name, visible = seq.pop(0)
            b = buttons[name]
            if b.isChecked() != visible:
                b.click()
            stack = self.gui.library_view.alternate_views.stack
            state = 'visible' if visible else 'hidden'

            def report():
                g = stack.geometry()
                print('TOGGLE', name, state, 'stack', g, flush=True)
                if name in ('Tag browser', 'Book details'):
                    base = self._toggle_base
                    if visible:
                        self.check(g.width() == base, f'{name} shown again: book area back to {base}px')
                    else:
                        self.check(g.width() > base, f'{name} hidden: book area wider ({g.width()} > {base})')
                step()
            self.later(500, report)
        step()

    def reset(self):
        # M4/L4: sync the viewer settings, then undo them as the Restore button does.
        from calibre.gui2 import gprefs
        from calibre.gui2.viewer.config import vprefs
        from calibre_plugins.adwaita_for_calibre import main as amain
        from calibre_plugins.adwaita_for_calibre import viewer
        prefs = amain.prefs()

        def state(label):
            print('RESET', label, 'names', gprefs['dark_palette_name'], gprefs['light_palette_name'],
                  'keys', sorted(gprefs['dark_palettes'] or {}), 'scheme',
                  (vprefs['session_data'] or {}).get('current_color_scheme'),
                  'flag', prefs['viewer_scheme_set'], flush=True)
        print('RESET viewer_running', viewer.viewer_running(), flush=True)
        state('before')
        viewer.sync(amain._THEME, prefs)
        state('synced')
        print('RESET unsync returned', viewer.unsync(prefs), flush=True)
        state('restored')
        self.next()

    def layoutmenu(self):
        # calibre's Layout popup, opened from the header bar's main menu (its status-bar button
        # is hidden): it drops from the top right, under the header bar.
        from calibre.gui2.layout_menu import LayoutMenu
        from qt.core import QToolButton
        m = self.gui.findChild(LayoutMenu)
        lb = getattr(self.gui, 'layout_button', None)
        self.check(lb is not None and not lb.isVisible(), 'status bar Layout button hidden')
        mb = self.gui.search_bar.findChild(QToolButton, 'adwaita_main_menu')
        act = next((a for a in mb.menu().actions() if a.text().startswith('Layout')), None) if mb else None
        self.check(act is not None, 'Layout… in the main menu')
        if m is None or act is None:
            self.next()
            return
        act.trigger()

        def done():
            top = m.inner.mapTo(self.gui, QPoint(0, 0)).y()
            hb = self.gui.search_bar.mapTo(self.gui, QPoint(0, self.gui.search_bar.height())).y()
            self.check(m.isVisible() and hb <= top <= hb + 20,
                       f'Layout popup under the header bar (top {top}, header bottom {hb})')
            self.save(self.gui, 'layoutmenu')
            m.hide()
            self.next()
        self.later(800, done)

    def hover(self):
        # Paint a tag-browser row as hovered (the delegate's own code path) and check its pen.
        from qt.core import QStyle, QStyleOptionViewItem
        tv = self.gui.tags_view
        ix = tv.model().index(0, 0)
        opt = QStyleOptionViewItem()
        tv.initViewItemOption(opt) if hasattr(tv, 'initViewItemOption') else None
        opt.rect = tv.visualRect(ix)
        opt.state |= QStyle.StateFlag.State_MouseOver
        d = tv.itemDelegate()
        print('HOVER text colour', d.text_color(True, opt.palette).name(),
              'normal', d.text_color(False, opt.palette).name(), flush=True)
        self.next()

    def firstrun(self):
        """FIRSTRUN=1 (run.sh): calibre at its own toolbar defaults, plugin never run before. The
        plugin switches calibre's toolbar to Small icons without text, and the search-bar buttons
        to no text, once, remembering they were unset; "Restore calibre's look"
        (toolbarprefs.restore) unsets them again."""
        if not os.environ.get('ADWAITA_FIRSTRUN'):
            self.next()
            return
        from calibre.gui2 import gprefs
        from calibre_plugins.adwaita_for_calibre.main import prefs
        from qt.core import Qt as _Qt
        from qt.core import QToolButton
        p = prefs()
        keys = ('toolbar_icon_size', 'toolbar_text', 'search_tool_bar_shows_text')
        gnome = {'toolbar_icon_size': 'small', 'toolbar_text': 'never', 'search_tool_bar_shows_text': False}
        self.check({k: gprefs[k] for k in keys if k in gprefs} == gnome,
                   f'first run sets Small icons, no text ({ {k: gprefs.get(k) for k in keys} })')
        labelled = [t for t in self.gui.search_bar.findChildren(QToolButton)
                    if t.isVisible() and t.text() and t.parent() not in self.gui.bars_manager.main_bars
                    and t.toolButtonStyle() != _Qt.ToolButtonStyle.ToolButtonIconOnly]
        self.check(not labelled,
                   f'first run: no labelled search-row buttons ({[t.text() for t in labelled]})')
        self.check(p['toolbar_adopted'] is True, 'first run is remembered')
        self.check(p['previous_toolbar'] == dict.fromkeys(keys),
                   f'first run remembers all three were unset ({p["previous_toolbar"]})')
        bar = self.gui.bars_manager.main_bars[0]
        icon_only = bar.toolButtonStyle() == _Qt.ToolButtonStyle.ToolButtonIconOnly
        self.check(bar.iconSize().width() == 16 and icon_only,
                   f'header toolbar at 16 px, icon-only ({bar.iconSize().width()}, {bar.toolButtonStyle()})')
        self.save(self.gui, 'firstrun')
        from calibre_plugins.adwaita_for_calibre import toolbarprefs
        toolbarprefs.restore(gprefs, p)
        self.check(not any(k in gprefs for k in keys), 'restore unsets all three again')
        self.check(p['toolbar_adopted'] is True, 'restore does not re-arm the first run')
        self.next()

    def jobsbutton(self):
        # The status bar is hidden by default (pref show_status_bar); Preferences -> Interface ->
        # "Show status bar" brings it back; while it is hidden, running jobs show as a header-bar
        # spinner button.
        from qt.core import QToolButton, QWidget
        gui = self.gui
        sb = gui.statusBar()
        jm = gui.job_manager
        self.check(sb.isHidden(), 'status bar hidden by default')
        b = gui.search_bar.findChild(QToolButton, 'adwaita_jobs_button')
        self.check(b is not None, 'jobs button in the header bar')
        main_menu = gui.search_bar.findChild(QToolButton, 'adwaita_main_menu').menu()
        self.check(not any(a.text() == 'Show status bar' for a in main_menu.actions()),
                   'no status bar entry at the top of the main menu')
        pm = gui.iactions['Preferences'].preferences_menu
        pm.aboutToShow.emit()  # what opening Preferences in the main menu does
        look = gui.iactions['Preferences'].action_map['Look & Feel']
        subs = [a.menu() for a in pm.actions() if a.menu() is not None]
        interface = next((m for m in subs if look in m.actions()), None)
        entries = interface.actions() if interface is not None else []
        entry = next((a for a in entries if a.text() == 'Show status bar'), None)
        where = interface.title() if interface is not None else None
        self.check(entry is not None and entry.isCheckable() and not entry.isChecked(),
                   f'unchecked "Show status bar" under Preferences -> {where}')
        if b is None or entry is None:
            self.next()
            return
        self.check(b.isHidden(), 'jobs button hidden with no jobs')
        jm.job_added.emit(1)  # what calibre's JobManager emits when a job starts
        self.check(not b.isHidden(), 'jobs button shown while a job runs')
        self.check('One running job' in b.toolTip(), f'jobs button tooltip ({b.toolTip()!r})')
        spinner = b.findChildren(QWidget)[0]
        self.check(spinner.running(), 'spinner animates while a job runs')

        def shown():
            self.save(gui.search_bar, 'jobsbutton')
            entry.trigger()
            self.check(not sb.isHidden(), 'menu entry shows the status bar')
            from calibre_plugins.adwaita_for_calibre.main import prefs
            self.check(prefs()['show_status_bar'] is True, 'menu entry saves the choice')
            self.check(b.isHidden(), 'jobs button hidden while the status bar shows')
            entry.trigger()
            self.check(sb.isHidden(), 'menu entry hides the status bar again')
            self.check(not b.isHidden(), 'jobs button back once the status bar hides')
            jm.job_done.emit(0)
            self.check(b.isHidden(), 'jobs button hidden when the last job ends')
            self.check(not spinner.running(), 'spinner stops when the last job ends')
            # Ctrl+Shift+S, the Hide Statusbar plugin's shortcut, through calibre's keyboard manager.
            keys = [k.toString() for k in gui.keyboard.keys_map.get('adwaita toggle status bar', ())]
            self.check(keys == ['Ctrl+Shift+S'], f'status bar shortcut is Ctrl+Shift+S ({keys})')
            self.check(entry in gui.actions(), 'shortcut works with the menu closed')
            sb.setVisible(True)  # shown by something else: the entry's check mark is stale
            entry.trigger()
            self.check(sb.isHidden(), 'shortcut toggles from the bar itself, not a stale check mark')
            self.check(prefs()['show_status_bar'] is False and not entry.isChecked(),
                       'shortcut saves the choice and updates the check mark')
            self.next()
        self.later(600, shown)

    def spinner(self):
        # The header-bar jobs spinner: how often it actually repaints, how long a repaint takes,
        # and which other widgets repaint along with it (all with a fake running job).
        import time

        from qt.core import QEvent, QObject, QToolButton, QWidget
        gui = self.gui
        b = gui.search_bar.findChild(QToolButton, 'adwaita_jobs_button')
        if b is None:
            self.next()
            return
        spinner = b.findChildren(QWidget)[0]
        stamps, others = [], {}

        class Watch(QObject):
            def eventFilter(self, obj, ev):
                if ev.type() == QEvent.Type.Paint:
                    if obj is spinner:
                        stamps.append(time.perf_counter())
                    else:
                        k = type(obj).__name__ + ':' + obj.objectName()
                        others[k] = others.get(k, 0) + 1
                return False
        w = Watch(gui)
        watched = [spinner] + [x for x in gui.findChildren(QWidget) if x.isVisible()] + [gui]
        for x in watched:
            x.installEventFilter(w)
        gui.job_manager.job_added.emit(1)

        def done():
            for x in watched:
                x.removeEventFilter(w)
            gaps = sorted((b2 - a) * 1000 for a, b2 in zip(stamps, stamps[1:], strict=False))
            if gaps:
                n = len(gaps)
                print(f'SPIN paints {len(stamps)} in 3 s; gap ms median {gaps[n // 2]:.1f} '
                      f'p90 {gaps[int(n * 0.9)]:.1f} max {gaps[-1]:.1f}', flush=True)
            top = sorted(others.items(), key=lambda kv: -kv[1])[:8]
            print('SPIN also repainted', top, flush=True)
            st = time.perf_counter()
            for _ in range(30):
                spinner.repaint()
            print(f'SPIN repaint {(time.perf_counter() - st) * 1000 / 30:.2f} ms', flush=True)
            gui.job_manager.job_done.emit(0)
            self.next()
        self.later(3000, done)

    def statusbar(self):
        # Toggle the status bar on and off again, as the Preferences entry / calibre's Layout do.
        sb = self.gui.statusBar()
        sb.setVisible(False)

        def back():
            self.save(self.gui, 'statusbar-hidden')
            sb.setVisible(True)
            self.later(600, lambda: (self.save(self.gui, 'statusbar'), self.next()))
        self.later(600, back)

    def focus(self):
        self.gui.search.setFocus()
        self.later(600, lambda: (self.save(self.gui.search_bar, 'focus'), self.next()))

    def main(self):
        tv = getattr(self.gui, 'tags_view', None)
        if tv is not None and tv.model().rowCount() > 0:
            for r in range(tv.model().rowCount()):
                ix = tv.model().index(r, 0)
                if 'Tags' in str(tv.model().data(ix)):
                    tv.expand(ix)
        w = int(os.environ.get('ADWAITA_SHOT_WIDTH', '0'))
        if w:
            self.gui.resize(w, self.gui.height())
        self.gui.library_view.select_rows([self.gui.library_view.model().id(0)])
        self.later(1500, lambda: (self.save(self.gui, 'main'), self.next()))

    def menu(self):
        lv = self.gui.library_view
        m = lv.context_menu
        m.popup(lv.mapToGlobal(QPoint(200, 120)))

        def done():
            self.save(m, 'menu')
            m.close()
            self.next()
        self.later(800, done)

    def menus(self):
        # Every action's drop-down menu plus the context menu's submenus, one shot each.
        seen, queue = set(), []
        for name, ac in sorted(self.gui.iactions.items()):
            m = ac.qaction.menu()
            if m is not None and id(m) not in seen:
                seen.add(id(m))
                queue.append((name, m))
        for a in self.gui.library_view.context_menu.actions():
            m = a.menu()
            if m is not None and id(m) not in seen:
                seen.add(id(m))
                queue.append(('ctx-' + a.text().replace('&', ''), m))

        def one():
            if not queue:
                self.next()
                return
            name, m = queue.pop(0)
            try:
                m.aboutToShow.emit()
            except Exception:
                pass
            m.popup(self.gui.mapToGlobal(QPoint(300, 200)))

            def done():
                safe = ''.join(c if c.isalnum() else '_' for c in name)
                self.save(m, 'm-' + safe)
                m.close()
                self.later(150, one)
            self.later(500, done)
        one()

    def grid(self):
        try:
            self.gui.library_view.alternate_views.show_view('grid')
        except Exception:
            traceback.print_exc()

        def done():
            self.save(self.gui, 'grid')
            try:
                self.gui.library_view.alternate_views.show_view(None)
            except Exception:
                pass
            self.next()
        self.later(1500, done)

    def prefs(self):
        from calibre.gui2.preferences.main import Preferences
        d = Preferences(self.gui)
        d.show()
        pages = [p for p in ('Look & feel', 'Adding books', 'Behavior')]

        def page(i=0):
            if i == 0:
                self.save(d, 'prefs')
            if i < len(pages):
                from calibre.customize.ui import preferences_plugins
                for p in preferences_plugins():
                    if p.gui_name == pages[i]:
                        d.show_plugin(p)
                        break
                self.later(1200, lambda: (self.save(d, 'prefs-' + pages[i].split()[0].lower()), page(i + 1)))
            else:
                d.hide()
                self.next()
        self.later(1500, page)

    def modal(self, name, opener):
        def grab():
            w = QApplication.activeModalWidget()
            if w is not None:
                if os.environ.get('ADWAITA_TREE'):
                    self.tree(w)
                self.save(w, name)
                w.reject()
        self.later(3000, grab)
        opener()
        self.later(500, self.next)

    def tree(self, root, depth=0, max_depth=9):
        # Widgets that paint a background of their own, with geometry: finds who draws what.
        from qt.core import QPoint, QWidget
        for w in root.findChildren(QWidget, options=Qt.FindChildOption.FindDirectChildrenOnly):
            if not w.isVisible():
                continue
            p = w.mapTo(root.window(), QPoint(0, 0))
            fill = w.autoFillBackground() or w.testAttribute(Qt.WidgetAttribute.WA_StyledBackground)
            print('TREE', '  ' * depth + type(w).__name__, w.objectName() or '-', p.x(), p.y(),
                  w.width(), w.height(), 'fill' if fill else '', flush=True)
            if depth < max_depth:
                self.tree(w, depth + 1, max_depth)

    def mdcheck(self):
        # Edit metadata (metadata.py tidy_dialog / status icons): one surface, top-aligned form,
        # sort-field state as a coloured icon only, dimmed row buttons that light up on hover.
        from calibre.gui2.metadata.single import ScrollArea
        from qt.core import QEvent, QGraphicsOpacityEffect, QToolButton

        def run():
            d = QApplication.activeModalWidget()
            try:
                checks(d)
            except Exception:
                traceback.print_exc()
                self.check(False, 'metadata checks ran without errors')
                if d is not None:
                    d.reject()
                self.later(500, self.next)

        def checks(d):
            self.check(d is not None and d.findChild(ScrollArea) is not None, 'edit metadata dialog opened')
            sa = d.findChild(ScrollArea)
            self.check(not sa.viewport().autoFillBackground() and not sa.widget().autoFillBackground(),
                       'metadata: one surface (scroll area transparent)')
            rating_y = d.rating.mapTo(d, QPoint(0, 0)).y()
            self.check(rating_y < d.height() // 2, f'metadata: fields top-aligned (Rating at y={rating_y})')
            ts = d.title_sort
            self.check(ts.styleSheet() == '', 'metadata: no coloured sort border')
            ts.setText(ts.text() + ' x')
            warn = ts.status_actions[1]
            self.check(warn.isVisible() and not warn.icon().isNull(),
                       'metadata: warning icon when sort differs')
            pub_r = d.publisher.mapTo(d, QPoint(d.publisher.width(), 0)).x()
            lang_r = d.languages.mapTo(d, QPoint(d.languages.width(), 0)).x()
            self.check(abs(pub_r - lang_r) <= 1,
                       f'metadata: Languages ends with the other fields ({lang_r} vs {pub_r})')
            dimmed = [b for b in d.findChildren(QToolButton)
                      if isinstance(b.graphicsEffect(), QGraphicsOpacityEffect)]
            self.check(len(dimmed) >= 6, f'metadata: row buttons dimmed ({len(dimmed)})')
            if dimmed:
                b = dimmed[0]
                QApplication.sendEvent(b, QEvent(QEvent.Type.Enter))
                self.check(b.graphicsEffect().opacity() == 1.0, 'metadata: row button full on hover')
                QApplication.sendEvent(b, QEvent(QEvent.Type.Leave))
            # Padding inside the formats list and the comments editor: their viewports are inset.
            from calibre.gui2.comments_editor import EditorWidget
            from calibre.gui2.metadata.basic_widgets import FormatList
            for cls, need in ((FormatList, 6), (EditorWidget, 8)):
                w = d.findChild(cls)
                if w is not None:
                    inset = w.viewport().geometry().top()
                    self.check(inset >= need, f'metadata: {cls.__name__} padded ({inset}px >= {need}px)')
            d.comments.html = '<p>' + 'A comment long enough to wrap onto several lines. ' * 12 + '</p>'
            self.later(300, lambda: (self.save(d, 'mdcheck'), d.reject(), self.later(500, self.next)))
        self.later(2500, run)
        self.gui.iactions['Edit Metadata'].edit_metadata(False)

    def prefsfit(self):
        # Every Preferences page fits its content: no scroll area on the page is narrower than
        # what it holds (plugin/prefsfit.py widens the dialog), unless the dialog already fills
        # the screen. Pages open one after another in one dialog, as a user would click them.
        from calibre.customize.ui import preferences_plugins
        from calibre.gui2.preferences.main import Preferences
        from calibre_plugins.adwaita_for_calibre import prefsfit
        d = Preferences(self.gui)
        d.resize(930, 700)  # calibre's size in the dev profile, before any page grew it
        d.show()
        plugins = list(preferences_plugins())

        def page(i=0):
            if i == len(plugins):
                d.hide()
                self.next()
                return
            d.show_plugin(plugins[i])
            self.later(700, lambda: measure(i))

        def measure(i):
            name = plugins[i].gui_name
            over = prefsfit.overflow(d.scroll_area)
            avail = d.screen().availableGeometry().width() - prefsfit.SCREEN_MARGIN
            print(f'PREFSFIT {name!r} overflow {over} dialog {d.width()} (limit {avail})', flush=True)
            self.check(over <= 0 or d.width() >= avail,
                       f'prefsfit: {name} fits ({over} px over, dialog {d.width()} px)')
            if name == 'Look & feel':
                self.save(d, 'prefsfit-lookfeel')
            page(i + 1)
        self.later(1000, page)

    def metadata(self):
        self.modal('metadata', lambda: self.gui.iactions['Edit Metadata'].edit_metadata(False))

    def news(self):
        self.modal('news', lambda: self.gui.iactions['Fetch News'].scheduler.show_dialog())

    def flip(self):
        # Exercise the live GNOME light/dark switch path (styleHints().colorSchemeChanged).
        from qt.core import Qt
        pm = QApplication.instance().palette_manager
        pm.color_palette = 'system'
        dark = pm.is_dark_theme
        pm.color_scheme_changed(Qt.ColorScheme.Light if dark else Qt.ColorScheme.Dark)
        self.later(1500, lambda: (self.save(self.gui, 'flipped'), self.next()))

    def views(self):
        # Click each switcher button, then use calibre's own grid toggle (the shortcut's
        # action) and check that the switcher follows.
        from qt.core import QFrame
        box = self.gui.findChild(QFrame, 'adwaita_view_switcher')
        av = self.gui.library_view.alternate_views
        if box is None:
            print('VIEWS no switcher', flush=True)
            self.next()
            return
        buttons = box._adwaita_buttons

        def current():
            return next((k for k, v in av.views.items() if v is av.current_view), None)

        def which():
            return next((k for k, b in buttons.items() if b.isChecked()), 'none')

        seq = [('click', 'grid'), ('click', 'bookshelf'), ('click', None), ('click', 'grid'),
               ('shortcut-grid', None), ('shortcut-bookshelf', None), ('click', None)]

        def step():
            if not seq:
                self.next()
                return
            kind, key = seq.pop(0)
            if kind == 'click':
                buttons[key].click()
            elif kind == 'shortcut-grid':
                self.gui.grid_view_button.action_toggle.trigger()
            else:
                self.gui.bookshelf_view_button.action_toggle.trigger()

            def report():
                from qt.core import QFrame
                sw = self.gui.findChild(QFrame, 'adwaita_view_switcher')
                print(f'VIEWS {kind} {key}: shown={current()} switcher={which()} '
                      f'search_w={self.gui.search.width()} switcher_x={sw.x()}', flush=True)
                self.check(current() == which(), f'view switcher follows {kind} {key} (shown {current()})')
                pos = (self.gui.search.width(), sw.x())
                first = getattr(self, '_views_pos', None)
                if first is None:
                    self._views_pos = pos
                else:
                    self.check(pos == first, f'header bar does not move on {kind} {key}')
                self.save(self.gui, f'views-{len(seq)}')
                step()
            self.later(700, report)
        step()

    def prefcheck(self):
        # Toolbars & menus: save with Preferences in neither the toolbar nor the menu bar.
        from calibre.gui2.preferences import AbortCommit
        from calibre.gui2.preferences.toolbar import ConfigWidget
        w = ConfigWidget(self.gui)
        w.genesis(self.gui)
        w.initialize()
        for key in ('toolbar', 'menubar'):
            m = w.models[key][1]
            orig = m.has_action
            m.has_action = lambda name, orig=orig: False if name == 'Preferences' else orig(name)
        # Drop the error dialog the original check would show, so the run cannot block.
        import calibre.gui2.preferences.toolbar as tb
        tb.error_dialog = lambda *a, **k: print('PREFCHECK error dialog:', a[1], flush=True)
        try:
            w.commit()
            print('PREFCHECK saved without Preferences in toolbar/menubar', flush=True)
            self.check(True, 'toolbar saves without Preferences (it is in the main menu)')
        except AbortCommit:
            self.check(False, 'toolbar saves without Preferences (it is in the main menu)')
        self.later(300, self.next)

    def switchanim(self):
        # The view switcher's raised toggle slides to the checked view (headerbar.SwitcherThumb,
        # txtbench's 200 ms ease-out), lands on its button, and jumps when calibre's "Disable
        # animations" is on.
        from calibre.gui2 import config
        from qt.core import QFrame, QSize, QWidget
        sw = self.gui.search_bar.findChild(QWidget, 'adwaita_view_switcher')
        thumb = sw.findChild(QFrame, 'adwaita_view_thumb') if sw is not None else None
        self.check(thumb is not None, 'switchanim: switcher has a thumb')
        if thumb is None:
            self.next()
            return
        bs = sw._adwaita_buttons
        lst, grid = bs[None], bs['grid']
        self.check(thumb.geometry() == lst.geometry(),
                   f'switchanim: thumb on List at start {thumb.geometry().getRect()}')
        was = config['disable_animations']
        config['disable_animations'] = False
        grid.click()

        def mid():
            x = thumb.x()
            print(f'SWITCHANIM mid x={x} list={lst.x()} grid={grid.x()}', flush=True)
            self.check(lst.x() < x < grid.x(), f'switchanim: thumb between List and Grid mid-slide (x {x})')
            self.later(400, landed)

        def landed():
            self.check(thumb.geometry() == grid.geometry(),
                       f'switchanim: thumb lands on Grid {thumb.geometry().getRect()}')
            from qt.core import QPoint, QRect
            pm = self.gui.grab(QRect(sw.mapTo(self.gui, QPoint(-6, -6)), sw.size() + QSize(12, 12)))
            path = os.path.join(self.dir, f'{self.tag}-switchanim.png')
            pm.scaled(pm.width() * 3, pm.height() * 3).save(path)
            config['disable_animations'] = True
            lst.click()
            self.later(20, instant)

        def instant():
            self.check(thumb.geometry() == lst.geometry(),
                       f'switchanim: thumb jumps to List with animations off {thumb.geometry().getRect()}')
            config['disable_animations'] = was
            self.later(300, self.next)
        self.later(60, mid)

    def searchheight(self):
        # The header's search field is drawn as tall as the view switcher (both 33 px boxes; the
        # field's background used to stop 3 px inside), unfocused and with the focus ring.
        from qt.core import QPoint, QRect, QSize, QWidget
        gui = self.gui
        hb = gui.search_bar
        search = gui.search
        sw = hb.findChild(QWidget, 'adwaita_view_switcher')

        def painted(w):
            """Top and bottom row the widget paints over the header, logical px in hb."""
            img = hb.grab().toImage()
            dpr = img.devicePixelRatio() or 1
            p = w.mapTo(hb, QPoint(0, 0))
            x = int((p.x() + w.width() // 2) * dpr)
            bg = img.pixel(x, int(2 * dpr))
            ys = [y for y in range(img.height()) if img.pixel(x, y) != bg]
            return (ys[0] / dpr, (ys[-1] + 1) / dpr) if ys else (None, None)

        def measure(tag):
            a, b = painted(sw), painted(search)
            print(f'SEARCHHEIGHT {tag} switcher {a} search {b}', flush=True)
            self.check(None not in a and a == b,
                       f'searchheight: {tag} field {b} drawn like the switcher {a}')

        self.check(sw is not None, 'searchheight: header has the view switcher')
        if sw is None:
            self.next()
            return
        measure('idle')
        search.setFocus()

        def focused():
            measure('focused')
            pm = hb.grab(QRect(search.mapTo(hb, QPoint(-8, -8)), search.size() + QSize(16, 16)))
            path = os.path.join(self.dir, f'{self.tag}-searchfocus.png')
            pm.scaled(pm.width() * 3, pm.height() * 3).save(path)
            gui.library_view.setFocus()
            self.later(300, self.next)
        self.later(500, focused)

    def winbuttons(self):
        # Integrated title bar: window buttons are libadwaita's 24 px circles, square (the QSS
        # radius makes any other box an oval) and centred on the header bar.
        from qt.core import QPoint, QToolButton
        hb = self.gui.search_bar
        bs = [b for b in self.gui.findChildren(QToolButton, 'adwaita_window_button') if b.isVisible()]
        self.check(bool(bs), 'winbuttons: integrated title bar has window buttons')
        for b in bs:
            y = b.mapTo(hb, QPoint(0, 0)).y()
            off = (y + b.height() / 2) - hb.height() / 2
            print(f'WINBUTTONS {b.toolTip()} {b.width()}x{b.height()} centre offset {off}', flush=True)
            self.check(b.width() == b.height() == 24,
                       f'winbuttons: {b.toolTip()} is {b.width()}x{b.height()} (24x24)')
            self.check(abs(off) <= 1, f'winbuttons: {b.toolTip()} centred on the header ({off:+.1f} px)')
        self.save_crop_window_buttons(bs)
        self.next()

    def save_crop_window_buttons(self, bs):
        from qt.core import QPoint, QRect
        if not bs:
            return
        last = bs[-1]
        end = last.mapTo(self.gui, QPoint(last.width(), last.height()))
        r = QRect(bs[0].mapTo(self.gui, QPoint(0, 0)), end)
        pm = self.gui.grab(r.adjusted(-60, -12, 12, 12))
        pm.scaled(pm.width() * 3, pm.height() * 3).save(os.path.join(self.dir, f'{self.tag}-winbuttons.png'))

    def closebtn(self):
        # Click the integrated title bar's close button the way a user would.
        from qt.core import QToolButton
        b = self.gui.findChild(QToolButton, 'adwaita_window_button')
        print('CLOSEBTN found', b is not None, flush=True)
        if b is not None:
            b.click()
        self.later(8000, lambda: (print('CLOSEBTN still running', flush=True), self.next()))

    # --- calibre configurations other than the dev profile's (scripts/dev/configs.md) ----------

    def cfg_geom(self, w):
        from qt.core import QPoint
        p = w.mapTo(self.gui, QPoint(0, 0))
        return [p.x(), p.y(), w.width(), w.height()]

    def cfg_measure(self, tag, shot=True):
        """Print one CFG line of geometry for the header and everything calibre may add around
        it, check the invariants, and save a screenshot."""
        import json

        from qt.core import QToolBar, QToolButton
        gui = self.gui
        hb = gui.search_bar
        bm = gui.bars_manager
        mb = gui.menuBar()
        visible = lambda w: w is not None and w.isVisible()  # noqa: E731
        bars = []
        for i, b in enumerate(bm.main_bars + bm.child_bars):
            if not b.isVisible():
                continue
            clipped = []
            for t in b.findChildren(QToolButton):
                if t.isVisible() and t.objectName() != 'qt_toolbar_ext_button':
                    hint = t.sizeHint()
                    if t.width() < hint.width() - 1 or t.height() < hint.height() - 1:
                        clipped.append(t.text() or t.toolTip())
            ext = b.findChild(QToolButton, 'qt_toolbar_ext_button')
            hidden = []
            for a in b.actions():
                if a.isSeparator() or not a.isVisible():
                    continue
                w = b.widgetForAction(a)
                if w is None or not w.isVisible():
                    # calibre's Donate is a widget in the toolbar; the overflow lists its action.
                    is_donate = b.donate_button is not None and w is b.donate_button
                    hidden.append((b.donate_action if is_donate else a).text().replace('&', ''))
            bars.append({'hidden': hidden, 'ext': self.cfg_geom(ext) if visible(ext) else None,
                         'bar': ['library', 'device', 'child'][i], 'in_header': b.parent() is hb,
                         'geom': self.cfg_geom(b), 'icon': b.iconSize().width(),
                         'style': int(b.toolButtonStyle().value), 'clipped': clipped,
                         'overflow': visible(ext)})
        stray = [type(t).__name__ for t in gui.findChildren(QToolBar)
                 if t.isVisible() and t not in bm.main_bars + bm.child_bars]
        rb = bm.reveal_bar
        wbtn = [self.cfg_geom(b) for b in hb.findChildren(QToolButton, 'adwaita_window_button')
                if b.isVisible()]
        d = {
            'tag': tag, 'window': [gui.width(), gui.height()], 'header': self.cfg_geom(hb),
            'menubar': self.cfg_geom(mb) if visible(mb) else None,
            'status': self.cfg_geom(gui.statusBar()) if visible(gui.statusBar()) else None,
            'bars': bars, 'stray_toolbars': stray,
            'reveal': self.cfg_geom(rb) if rb.isVisible() else None,
            'search_w': gui.search.width() if visible(gui.search) else 0,
            'labelled': sorted({t.text().replace('&', '') for t in hb.findChildren(QToolButton)
                                if t.isVisible() and t.text() and t.parent() not in bm.main_bars
                                and t.toolButtonStyle() != Qt.ToolButtonStyle.ToolButtonIconOnly}),
            'window_buttons': wbtn,
            'central': self.cfg_geom(gui.centralWidget()),
        }
        print('CFG', json.dumps(d), flush=True)
        self.check(hb.isVisible(), f'{tag}: header bar visible')
        self.check(d['reveal'] is None, f'{tag}: no device reveal band ({d["reveal"]})')
        from calibre.gui2 import gprefs
        allowed = set()
        if gprefs['search_tool_bar_shows_text']:  # calibre's own setting: those keep their text
            allowed = {w.text().replace('&', '') for w in bm.search_tool_bar.search_tool_bar_widgets
                       if isinstance(w, QToolButton) and w.isVisible() and w.text()}
            self.check(bool(allowed) and set(d['labelled']) == allowed,
                       f'{tag}: search-row buttons keep their text as calibre is set to ({d["labelled"]})')
        else:
            self.check(not d['labelled'], f'{tag}: header buttons icon-only (labelled: {d["labelled"]})')
        for bar in bars:
            if bar['bar'] != 'child':
                self.check(bar['in_header'], f'{tag}: {bar["bar"]} toolbar inside the header bar')
                self.cfg_overflow(tag, bar)
            self.check(not bar['clipped'], f'{tag}: no clipped {bar["bar"]} buttons {bar["clipped"]}')
        if shot:
            self.save(gui, 'cfg-' + tag)
        return d

    def cfg_overflow(self, tag, bar):
        """Toolbar actions that don't fit must stay reachable: the header's own overflow button
        shows exactly while something is hidden, with a drawn icon, and its menu lists exactly
        the hidden actions. Qt's own overflow button (drawn as nothing) takes no visible space."""
        from qt.core import QToolButton
        bm = self.gui.bars_manager
        b = bm.main_bars[0 if bar['bar'] == 'library' else 1]
        ob = getattr(b, '_adwaita_overflow', None)
        if ob is None:
            self.check(not bar['hidden'],
                       f'{tag}: {bar["bar"]} buttons hidden with no overflow button {bar["hidden"]}')
            return
        shown = not ob.isHidden()
        self.check(shown == bool(bar['hidden']),
                   f'{tag}: overflow button shown exactly when buttons are hidden ({shown}, {bar["hidden"]})')
        if shown:
            self.check(not ob.icon().isNull(), f'{tag}: overflow button has an icon')
            from qt.core import QPoint
            right = max(w.mapTo(self.gui, QPoint(w.width(), 0)).x() for a in b.actions()
                        if (w := b.widgetForAction(a)) is not None and w.isVisible())
            gap = ob.mapTo(self.gui, QPoint(0, 0)).x() - right
            self.check(0 <= gap <= 8,
                       f'{tag}: overflow button right after the last visible button ({gap} px)')
            menu = ob.menu()
            menu.aboutToShow.emit()
            listed = [a.text().replace('&', '') for a in menu.actions() if not a.isSeparator()]
            want = [h for h in bar['hidden'] if h]
            self.check(listed == want, f'{tag}: overflow menu lists the hidden buttons ({listed} vs {want})')
        ext = b.findChild(QToolButton, 'qt_toolbar_ext_button')
        if ext is not None and ext.isVisible():
            self.check(ext.width() <= 1, f'{tag}: Qt overflow button takes no space ({ext.width()} px)')

    def cfg_menubar_drag(self, tag):
        """Integrated title bar: a press on an empty part of the menu bar moves the window; a
        press on a menu title opens the menu instead."""
        from qt.core import QEvent, QMouseEvent, QPoint, QPointF, Qt
        gui = self.gui
        frame = getattr(gui, '_adwaita_frame', None)
        mb = gui.menuBar()
        if frame is None or getattr(frame, 'header', None) is None or not mb.isVisible():
            return
        moves = []
        orig = getattr(frame, 'start_move', None)
        frame.start_move = lambda: moves.append(1)
        try:
            def press(pt):
                ev = QMouseEvent(QEvent.Type.MouseButtonPress, QPointF(pt), QPointF(mb.mapToGlobal(pt)),
                                 Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
                                 Qt.KeyboardModifier.NoModifier)
                frame.last_press = (0, None)
                QApplication.sendEvent(mb, ev)
                rel = QMouseEvent(QEvent.Type.MouseButtonRelease, QPointF(pt), QPointF(mb.mapToGlobal(pt)),
                                  Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton,
                                  Qt.KeyboardModifier.NoModifier)
                QApplication.sendEvent(mb, rel)
            empty = QPoint(mb.width() - 20, mb.height() // 2)
            press(empty)
            self.check(len(moves) == 1, f'{tag}: empty menu bar area drags the window ({len(moves)} moves)')
            first = mb.actionGeometry(mb.actions()[0]).center() if mb.actions() else None
            if first is not None:
                moves.clear()
                press(first)
                self.check(not moves, f'{tag}: a menu title does not drag the window')
                if mb.activeAction() is not None:
                    mb.activeAction().menu().close() if mb.activeAction().menu() else None
        finally:
            if orig is not None:
                frame.start_move = orig
            else:
                del frame.start_move

    def cfg_childbar_inset(self, tag):
        """calibre's bottom toolbar: its first button clears the rounded corner, inset like the
        header bar's (8 px)."""
        from qt.core import QToolButton
        cb = self.gui.bars_manager.child_bars[0]
        btns = [t for t in cb.findChildren(QToolButton)
                if t.isVisible() and t.objectName() != 'qt_toolbar_ext_button']
        if not btns:
            return
        left = min(t.x() for t in btns)
        self.check(left >= 8, f'{tag}: bottom toolbar buttons inset from the corner ({left} px)')

    def cfg_corners(self, tag):
        """Integrated title bar: pixels in the four areas outside the rounded corners must match
        the baseline (shadow only); a square bar painted there differs."""
        frame = getattr(self.gui, '_adwaita_frame', None)
        if frame is None or getattr(frame, 'header', None) is None or frame.tight():
            return
        img = self.gui.grab().toImage()
        dpr = img.devicePixelRatio()
        path = frame.corner_path()
        r = path.boundingRect()
        px = []
        y = r.top()
        while y < r.bottom():
            x = r.left()
            while x < r.right():
                from qt.core import QPointF
                if path.contains(QPointF(x + 0.5, y + 0.5)):
                    px.append(img.pixel(int(x * dpr), int(y * dpr)))
                x += 1
            y += 1
        if tag == 'baseline':
            self.cfg_corner_base = px
            return
        base = getattr(self, 'cfg_corner_base', None)
        if base is None or len(base) != len(px):
            print('CFG corners', tag, 'no comparable baseline', flush=True)
            return
        # Compare transparency, not colour: the anti-aliased edge takes the colour of whatever
        # sits in the corner (a toolbar instead of a pane), but must stay as transparent.
        diff = sum(1 for a, b in zip(base, px, strict=True) if abs((a >> 24) - (b >> 24)) > 8)
        self.check(diff == 0,
                   f'{tag}: rounded corners intact ({diff} of {len(px)} corner pixels less transparent)')

    def outline(self):
        """Integrated title bar: libadwaita's window hairlines. At the middle of each edge, the
        pixel just inside is the one 2 px further in with white 7 % over it, and the pixel just
        outside is at least 5 % more opaque than the shadow next to it."""
        frame = getattr(self.gui, '_adwaita_frame', None)
        if frame is None or getattr(frame, 'header', None) is None or frame.tight():
            print('OUTLINE skipped: integrated title bar off or maximized', flush=True)
            self.later(100, self.next)
            return

        def measure():
            from qt.core import QColor
            img = self.gui.grab().toImage()
            self.save(self.gui, 'outline')
            dpr = img.devicePixelRatio()
            r = frame.content_rect()
            cx, cy = (r.left() + r.right()) / 2, (r.top() + r.bottom()) / 2

            def px(x, y):
                return QColor.fromRgba(img.pixel(int((x + 0.5) * dpr), int((y + 0.5) * dpr)))

            edges = (('left', (r.left(), cy), (1, 0)), ('right', (r.right() - 1, cy), (-1, 0)),
                     ('top', (cx, r.top()), (0, 1)), ('bottom', (cx, r.bottom() - 1), (0, -1)))
            for name, edge, step in edges:
                (x, y), (dx, dy) = edge, step
                inner, body = px(x, y), px(x + 2 * dx, y + 2 * dy)
                want = [round(c * 0.93 + 255 * 0.07) for c in (body.red(), body.green(), body.blue())]
                got = [inner.red(), inner.green(), inner.blue()]
                off = max(abs(a - b) for a, b in zip(want, got, strict=True))
                self.check(off <= 3,
                           f'outline {name}: inner pixel {got} vs body {body.name()} + white 7 % {want}')
                ring, shadow = px(x - dx, y - dy).alpha(), px(x - 2 * dx, y - 2 * dy).alpha()
                self.check(ring - shadow >= 8, f'outline {name}: ring alpha {ring} vs shadow {shadow}')
            self.next()
        self.later(800, measure)

    def configs(self):
        """Switch calibre through toolbar / menu bar / device setups live, as its preferences do,
        measuring and screenshotting each, then restore. ONLY=configs; CFG lines in the log."""
        from calibre.gui2 import gprefs
        gui = self.gui
        bm = gui.bars_manager
        # (set in the profile?, value): keys calibre only has as defaults must end up unset again.
        saved = {k: (k in gprefs, gprefs[k]) for k in (
            'toolbar_icon_size', 'toolbar_text', 'action-layout-toolbar', 'action-layout-toolbar-device',
            'action-layout-toolbar-child', 'action-layout-menubar', 'action-layout-menubar-device',
            'action-layout-searchbar', 'search_tool_bar_shows_text')}
        size0 = (gui.width(), gui.height())
        device_dir = os.environ.get('ADWAITA_DEVICE_DIR', '')

        def setp(key, value):
            gprefs[key] = value

        def orig(key):
            return saved[key][1]

        def rebuild():
            bm.init_bars()
            bm.update_bars()
            bm.apply_settings()

        def restore():
            for k, (present, v) in saved.items():
                if present:
                    gprefs[k] = v
                elif k in gprefs:
                    del gprefs[k]
            rebuild()
            gui.resize(*size0)

        steps = []

        def add(tag, apply, settle=900, after=None):
            steps.append((tag, apply, settle, after))

        add('baseline', lambda: None)
        add('menubar', lambda: (setp('action-layout-menubar', ('Add Books', 'Edit Metadata', 'Preferences')),
                                rebuild()))
        add('menubar-off', lambda: (setp('action-layout-menubar', orig('action-layout-menubar')), rebuild()))
        add('childbar', lambda: (setp('action-layout-toolbar-child', ('Add Books', 'View', 'Convert Books')),
                                 rebuild()))
        add('childbar+status', lambda: gui.statusBar().setVisible(True))
        add('childbar-off', lambda: (gui.statusBar().setVisible(False),
                                     setp('action-layout-toolbar-child', orig('action-layout-toolbar-child')),
                                     rebuild()))
        for size in ('small', 'mid-small', 'medium', 'large', 'off'):
            for text in ('never', 'auto', 'always'):
                add(f'tb-{size}-{text}', lambda size=size, text=text: (
                    setp('toolbar_icon_size', size), setp('toolbar_text', text), bm.apply_settings()),
                    settle=500)
        add('tb-restore', lambda: (setp('toolbar_icon_size', orig('toolbar_icon_size')),
                                   setp('toolbar_text', orig('toolbar_text')), bm.apply_settings()))
        for w in (1200, 1000, 800):
            add(f'width-{w}', lambda w=w: gui.resize(w, size0[1]))
        add('width-restore', lambda: gui.resize(*size0))
        donate = tuple(orig('action-layout-toolbar')) + ('Donate',)
        add('donate', lambda: (setp('action-layout-toolbar', donate), rebuild()))
        add('searchbar-extra', lambda: (
            setp('action-layout-toolbar', orig('action-layout-toolbar')),
            setp('action-layout-searchbar', ('Sort By', 'Mark Books', 'Pick Random Book', 'Quickview')),
            rebuild()))
        add('searchtext-on', lambda: (setp('search_tool_bar_shows_text', True), rebuild()))
        add('searchtext-off', lambda: (setp('search_tool_bar_shows_text', orig('search_tool_bar_shows_text')),
                                       rebuild()))
        add('searchbar-restore', lambda: (setp('action-layout-searchbar', orig('action-layout-searchbar')),
                                          rebuild()))
        add('narrow-layout', lambda: gui.layout_container.change_layout(gui, False), settle=1200)
        add('wide-layout', lambda: gui.layout_container.change_layout(gui, True), settle=1200)
        add('quickview', lambda: (gui.library_view.select_rows([0]),
                                  gui.iactions['Quickview'].qaction.trigger()), settle=1500)
        add('quickview-off', lambda: gui.iactions['Quickview'].qaction.trigger())
        if device_dir:
            nils = ('Add Books', 'Fetch News', 'Location Manager', 'Browse Notes', 'Browse Annotations', None,
                    'Preferences', 'Layout Actions')
            for variant, layout in (('default', orig('action-layout-toolbar-device')), ('nils', nils)):
                add(f'device-{variant}-connect', lambda layout=layout: (
                    setp('action-layout-toolbar-device', layout), rebuild(),
                    gui.connect_to_folder_named(device_dir)), settle=0, after='reveal')
                add(f'device-{variant}', lambda: None, settle=2500)
                lm = gui.location_manager
                add(f'device-{variant}-view', lambda lm=lm: lm._location_selected('main'), settle=1500)
                add(f'device-{variant}-library', lambda: gui.location_manager._location_selected('library'),
                    settle=1000)
                add(f'device-{variant}-ejected', lambda: gui.disconnect_mounted_device(), settle=2500)
        add('restored', restore)

        def run():
            if not steps:
                self.next()
                return
            tag, apply, settle, after = steps.pop(0)
            try:
                apply()
            except Exception:
                traceback.print_exc()
                self.check(False, f'{tag}: applying the setup raised')

            def measure():
                try:
                    self.cfg_measure(tag)
                    self.cfg_corners(tag)
                    if tag == 'menubar':
                        self.cfg_menubar_drag(tag)
                    if tag.startswith('childbar') and tag != 'childbar-off':
                        self.cfg_childbar_inset(tag)
                except Exception:
                    traceback.print_exc()
                run()

            if after == 'reveal':
                # 250 ms after the device mounts: mid-way through calibre's 1 s reveal sweep, if any.
                deadline = [60]

                def poll():
                    deadline[0] -= 1
                    if gui.location_manager.has_device:
                        self.later(250, lambda: (self.cfg_measure(tag + '-reveal'), run()))
                    elif deadline[0] <= 0:
                        self.check(False, f'{tag}: the folder device never connected')
                        run()
                    else:
                        self.later(100, poll)
                poll()
            else:
                self.later(settle, measure)
        run()

    def geomdump(self):
        """Every visible widget's class, name, place and size in the main window and the main
        dialogs, one GEOM line each (dev only: diff two Qt versions, e.g. OLDQT=1 run.sh)."""
        from qt.core import QPoint, QWidget

        def dump(ctx, root):
            for w in [root] + root.findChildren(QWidget):
                if not w.isVisible() or w.window() is not root.window():
                    continue
                p = w.mapTo(root.window(), QPoint(0, 0))
                path = []
                x = w
                while x is not None and x is not root.window():
                    path.append(type(x).__name__ + (('#' + x.objectName()) if x.objectName() else ''))
                    x = x.parentWidget()
                h = w.sizeHint()
                print(f'GEOM {ctx} {"/".join(reversed(path[-6:] if len(path) > 6 else path))} '
                      f'@{p.x()},{p.y()} {w.width()}x{w.height()} hint{h.width()}x{h.height()}', flush=True)

        dump('main', self.gui)
        from calibre.gui2.preferences.main import Preferences
        d = Preferences(self.gui)
        d.show()

        def lookfeel():
            dump('prefs', d)
            from calibre.customize.ui import preferences_plugins
            for p in preferences_plugins():
                if p.gui_name == 'Look & feel':
                    d.show_plugin(p)
                    break
            self.later(1500, after_lf)

        def after_lf():
            dump('lookfeel', d)
            self.save(d, 'geom-lookfeel')
            d.hide()
            self.later(500, md)

        def md():
            def grab():
                w = QApplication.activeModalWidget()
                if w is not None:
                    dump('metadata', w)
                    self.save(w, 'geom-metadata')
                    w.reject()
                self.later(800, news)
            self.later(3000, grab)
            self.gui.iactions['Edit Metadata'].edit_metadata(False)

        def news():
            def grab():
                w = QApplication.activeModalWidget()
                if w is not None:
                    dump('news', w)
                    self.save(w, 'geom-news')
                    w.reject()
                self.later(500, self.next)
            self.later(3000, grab)
            self.gui.iactions['Fetch News'].scheduler.show_dialog()

        self.later(1500, lookfeel)

    def headerdump(self):
        """Every item of the header bar's layout: geometry, size hints and policy, plus each main
        toolbar's overflow button (dev only: where the header's width goes)."""
        from qt.core import QStyle, QToolButton
        hb = self.gui.search_bar
        lay = hb._layout
        for i in range(lay.count()):
            it = lay.itemAt(i)
            w = it.widget()
            g = it.geometry()
            if w is None:
                kind = 'spacer' if it.spacerItem() is not None else 'item'
                print(f'HDR {i:2} {kind:28} x{g.x():5} w{g.width():4} hint{it.sizeHint().width():5} '
                      f'stretch{lay.stretch(i)}', flush=True)
                continue
            name = (type(w).__name__ + ':' + w.objectName())[:28]
            print(f'HDR {i:2} {name:28} x{g.x():5} w{g.width():4} hint{w.sizeHint().width():5} '
                  f'min{w.minimumSizeHint().width():5} vis{int(w.isVisible())} '
                  f'pol{w.sizePolicy().horizontalPolicy().name} stretch{lay.stretch(i)}', flush=True)
        st = hb.style()
        print('HDR ext extent', st.pixelMetric(QStyle.PixelMetric.PM_ToolBarExtensionExtent), flush=True)
        for b in self.gui.bars_manager.main_bars:
            ext = b.findChild(QToolButton, 'qt_toolbar_ext_button')
            if ext is not None:
                print('HDR ext', type(ext).__name__, 'icon null', ext.icon().isNull(), 'hint', ext.sizeHint(),
                      'vis', ext.isVisible(), flush=True)
        self.next()

    def quit(self):
        if os.environ.get('ADWAITA_SMOKE'):
            print(f'SMOKE {"OK" if not self.failures else "FAILED"} '
                  f'({len(self.failures)} failure{"s" if len(self.failures) != 1 else ""})', flush=True)
        QApplication.instance().exit(1 if self.failures else 0)
