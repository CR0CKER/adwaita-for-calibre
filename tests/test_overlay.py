import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'plugin'))

import overlay  # noqa: E402


class Slider(unittest.TestCase):
    def test_page_share_sets_length(self):
        # 100 of 400 visible: a quarter of the groove
        self.assertEqual(overlay.slider_span(400, 0, 300, 100, 0), (0, 100))

    def test_minimum_length(self):
        start, length = overlay.slider_span(400, 0, 100000, 10, 0)
        self.assertEqual(length, overlay.MIN_LENGTH)

    def test_value_moves_slider_to_the_end(self):
        self.assertEqual(overlay.slider_span(400, 0, 300, 100, 300), (300, 100))
        self.assertEqual(overlay.slider_span(400, 0, 300, 100, 150), (150, 100))

    def test_upside_down_mirrors(self):
        self.assertEqual(overlay.slider_span(400, 0, 300, 100, 0, upside_down=True), (300, 100))

    def test_groove_shorter_than_minimum(self):
        self.assertEqual(overlay.slider_span(30, 0, 1000, 10, 500), (0, 30))

    def test_no_range_fills_groove(self):
        self.assertEqual(overlay.slider_span(400, 0, 0, 100, 0), (0, 400))


class Pill(unittest.TestCase):
    def test_idle_is_thin_near_the_edge(self):
        # libadwaita: 3 px slider, trough margin 4 px
        offset, width = overlay.pill(overlay.EXTENT, 0.0)
        self.assertEqual(width, 3)
        self.assertEqual(overlay.EXTENT - offset - width, 4)

    def test_hovered_is_wide(self):
        offset, width = overlay.pill(overlay.EXTENT, 1.0)
        self.assertEqual(width, 8)
        self.assertEqual(overlay.EXTENT - offset - width, overlay.HOVER_MARGIN)

    def test_halfway(self):
        self.assertAlmostEqual(overlay.pill(overlay.EXTENT, 0.5)[1], 5.5)


class Fade(unittest.TestCase):
    def test_ease_out_cubic(self):
        self.assertEqual(overlay.ease_out_cubic(0.0), 0.0)
        self.assertEqual(overlay.ease_out_cubic(1.0), 1.0)
        self.assertAlmostEqual(overlay.ease_out_cubic(0.5), 0.875)

    def test_gtk_timings(self):
        # gtkscrolledwindow.c INDICATOR_FADE_OUT_DELAY / INDICATOR_FADE_OUT_DURATION
        self.assertEqual(overlay.HOLD_MS, 2000)
        self.assertEqual(overlay.FADE_MS, 1000)


class Colours(unittest.TestCase):
    def test_light_base_dark_pill_white_outline(self):
        c = overlay.colours(dark=False)
        self.assertEqual(c['fg'][:3], (0, 0, 6))
        self.assertAlmostEqual(c['fg'][3], 0.8)
        self.assertEqual(c['outline'], (255, 255, 255, 1.0))

    def test_dark_base_white_pill_dark_outline(self):
        c = overlay.colours(dark=True)
        self.assertEqual(c['fg'], (255, 255, 255, 1.0))
        self.assertEqual(c['outline'], (0, 0, 12, 0.95))

    def test_slider_alpha_by_state(self):
        # libadwaita: currentColor 20 %, 40 % on hover, 60 % pressed
        self.assertEqual(overlay.slider_alpha(hover=False, pressed=False), 0.2)
        self.assertEqual(overlay.slider_alpha(hover=True, pressed=False), 0.4)
        self.assertEqual(overlay.slider_alpha(hover=True, pressed=True), 0.6)


if __name__ == '__main__':
    unittest.main()
