"""Check the model and the printed comparison roles separately from saved previews."""

from math import log10, pi, sin
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/ic-paper-figures/scripts"))
from colors import role  # noqa: E402
from ns_sar import convert, fraction  # noqa: E402
from multiphase import ripple, extrema, VO, VX, FS, L, DUTY, LOAD  # noqa: E402


class ErrorFeedbackTests(unittest.TestCase):
    def test_trial_order_midrise_and_memory(self):
        trials, word, residual = convert()
        self.assertEqual(trials, [(16, 1), (24, 0), (20, 1), (22, 0), (21, 1)])
        self.assertEqual(word, 21)
        self.assertAlmostEqual(residual, -0.15)
        for i in range(32):
            for previous in (-0.375, 0, 0.25):
                x = i + 0.5 - previous
                trial, output, r = convert(x, previous)
                self.assertEqual(output, i)
                self.assertEqual(sum(keep << (4 - j) for j, (_, keep) in enumerate(trial)), i)
                self.assertEqual(r, 0)
        for x in [-0.01, 32]:
            with self.assertRaises(ValueError):
                convert(x, 0)

    def test_integrated_noise(self):
        n = 20000
        for osr in (1, 2, 16, 64, 1e6):
            integrated = sum(4 * sin(pi * (i + 0.5) / (2 * n * osr)) ** 2 for i in range(n)) / (
                osr * n
            )
            self.assertAlmostEqual(fraction(osr) / integrated, 1, places=7)
            self.assertEqual(fraction(osr, False), 1 / osr)
        self.assertAlmostEqual(10 * log10(fraction(16, False) / fraction(16)), 18.92, places=2)
        with self.assertRaises(ValueError):
            fraction(0)


class InterleavingTests(unittest.TestCase):
    def test_current_balance_and_extrema(self):
        for phase in (0, 1):
            start = phase / 2
            peak = ripple(start + DUTY, phase)
            valley = ripple(start, phase)
            self.assertAlmostEqual((peak - valley) * FS * L / DUTY, VX - VO)
            self.assertAlmostEqual((valley - peak) * FS * L / (1 - DUTY), -VO)
            self.assertAlmostEqual(sum(ripple(j / 800, phase) for j in range(800)) / 800, LOAD / 2)
        for j in range(80):
            self.assertAlmostEqual(ripple(j / 80, 0), ripple(j / 80 + 0.5, 1))
        for (low, high), pp in zip(extrema(), (468.75, 468.75, 187.50)):
            self.assertAlmostEqual((high - low) * 1000, pp)
        with self.assertRaises(ValueError):
            ripple(0, 2)

    def test_color_roles_in_exported_artwork(self):
        for scheme, names in [
            ("comparison", ("class_ab", "ns_sar", "vco", "sram", "quadrature", "link", "ota")),
            ("charge_and_drive", ("imager",)),
            ("three_clocks", ("multiphase",)),
        ]:
            for name in names:
                with (
                    self.subTest(name=name),
                    ZipFile(ROOT / "examples" / (name + ".pptx")) as deck,
                ):
                    xml = deck.read("ppt/slides/slide1.xml")
                    for ink in role(scheme):
                        self.assertIn(('val="' + ink + '"').encode(), xml)
