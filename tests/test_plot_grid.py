"""Check grid coordinates and native, print-scale rendering."""

import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/figfet/scripts"))
from native_page import read_page  # noqa: E402
from plot_grid import divisions, draw_grid, reserve  # noqa: E402
from symbols import canvas  # noqa: E402


class PlotGridTests(unittest.TestCase):
    def test_tick_positions_and_density(self):
        # An uneven first interval and reversed tick order are common on a sweep.
        ticks = [100, 60, 20, 20, 10, 0]
        major, minor = divisions(0, 100, ticks)
        sparse_major, sparse_minor = divisions(0, 100, ticks, transient=True)
        self.assertEqual(major, [10, 20, 60])
        self.assertEqual(major, sparse_major)
        self.assertGreater(len(minor), len(sparse_minor))
        for sub in (minor, sparse_minor):
            self.assertTrue(any(20 < x < 60 for x in sub))
            self.assertTrue(all(0 < x < 100 for x in sub))
            self.assertTrue(set(major).isdisjoint(sub))
        # Narrow intervals should not acquire an unreadable set of fine lines.
        self.assertFalse(divisions(0, 16, [0, 8, 16])[1])

    def test_offset_log_axis(self):
        # Half a decade at each end, with no labels at the two whole decades.
        major, minor = divisions(20, 180, [20, 180], decades=(2.5, 4.5))
        self.assertEqual(major, [60, 140])
        for factor in (2, 5):
            expected = 60 + 80 * math.log10(factor)
            self.assertTrue(any(math.isclose(x, expected) for x in minor))
        self.assertTrue(all(20 < x < 180 for x in minor))
        self.assertFalse(any(math.isclose(x, 100) for x in minor))

    def test_native_strokes_and_white_backings(self):
        deck, shapes = canvas(100, width=252)
        draw_grid(shapes, (20, 10, 220, 90), [20, 120, 220], [90, 50, 10])
        reserve(shapes, 185, 30, 50, 20, legend=True)
        reserve(shapes, 65, 48, 28)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "grid.pptx"
            deck.save(path)
            _, marks = read_page(path, 88.9)

        main = [m for m in marks if m.name == "Grid"]
        sub = [m for m in marks if m.name == "Minor grid"]
        self.assertCountEqual([m.box for m in main], [(120, 10, 120, 90), (20, 50, 220, 50)])
        self.assertTrue(sub)
        for family, width, color in [(main, 0.48, "#7F7F7F"), (sub, 0.33, "#BFBFBF")]:
            for mark in family:
                self.assertTrue(mark.solid)
                self.assertAlmostEqual(mark.stroke, width, places=3)
                self.assertEqual(mark.ink, color)

        areas = {m.name: m for m in marks if m.kind == "rect"}
        legend, reading = areas["Legend area"], areas["Reading area"]
        self.assertEqual(legend.box, (160, 20, 210, 40))
        self.assertEqual(legend.fill, "#FFFFFF")
        self.assertTrue(legend.solid)
        self.assertEqual(legend.ink, "#000000")
        self.assertEqual(reading.fill, "#FFFFFF")
        self.assertFalse(reading.solid)
