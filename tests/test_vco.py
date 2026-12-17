"""Regression checks for the LC oscillator schematic and analytical model."""

import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/ic-paper-figures/scripts"))
import vco  # noqa: E402


class OscillatorTests(unittest.TestCase):
    def test_resonance_and_tuning(self):
        f0 = vco.frequency()
        self.assertAlmostEqual(f0 / 1e9, 4.9833, places=4)
        self.assertAlmostEqual(1e12 / f0, 200.67, places=2)
        for code in range(4):
            f = vco.frequency(0.6, code)
            self.assertAlmostEqual((math.tau * f) ** 2 * 2e-9 * (410 + 50 * code) * 1e-15, 1)
            eps = 1e-5
            for v in (0.1, 0.6, 1.1):
                diff = (vco.frequency(v + eps, code) - vco.frequency(v - eps, code)) / (2 * eps)
                self.assertGreater(diff, 0)
                self.assertAlmostEqual(vco.gain(v, code) / diff, 1)
            if code:
                self.assertLess(f, vco.frequency(0.6, code - 1))
        with self.assertRaises(ValueError):
            vco.frequency(0.5, 4)

    def test_feedback_and_current_sum(self):
        for step in range(1, 100):
            t = step / (100 * vco.frequency())
            p, n, left, right = vco.steering(t)
            self.assertAlmostEqual(p + n, 2 * vco.VDD)
            self.assertAlmostEqual(left + right, 1)
            # A higher vP drives the right transistor and pulls vN lower.
            self.assertGreaterEqual((p - n) * (right - left), 0)
            self.assertAlmostEqual(vco.steering(t + 1 / vco.frequency())[0], p)

    def test_integrated_ssb(self):
        self.assertAlmostEqual(10 * math.log10(vco.ssb(1e6)), -119.586, places=3)
        # Integrate by midpoint over log-spaced bins with both sidebands.
        low, high = vco.BAND
        n = 12000
        bins = [low * (high / low) ** (i / n) for i in range(n + 1)]
        total = math.fsum(vco.ssb((a + b) / 2) * (b - a) for a, b in zip(bins, bins[1:]))
        rms = math.sqrt(2 * total) / (math.tau * vco.frequency())
        self.assertAlmostEqual(vco.jitter() / rms, 1, places=6)
        self.assertAlmostEqual(vco.jitter() * 1e15, 174.35, places=2)
        with self.assertRaises(ValueError):
            vco.jitter(0, 1e6)

    def test_crossed_gates_and_binary_bank(self):
        slide = vco.vco().slides[0]
        self.assertEqual([p.name[:3] for p in slide.shapes], ["(a)", "(b)", "(c)", "(d)"])
        tank = slide.shapes[0]

        def coords(edge):
            return tuple(
                round(v / 25400, 3) for v in (edge.begin_x, edge.begin_y, edge.end_x, edge.end_y)
            )

        core = [el for el in tank.shapes if el.name.startswith(("M1 /", "M2 /"))]
        self.assertEqual(len(core), 2)
        for branch, x in zip(core, (80, 176)):
            edges = [coords(s) for s in branch.shapes if s.name == "Signal"]
            self.assertEqual(edges[0][:2], (x, 95))
            self.assertEqual(edges[0][2:], edges[1][:2])
            self.assertEqual(edges[1][2:], edges[2][:2])
            self.assertEqual(edges[2][2:], (161 if x == 80 else 95, 130))
        banks = [el for el in tank.shapes if el.name.startswith("Capacitor bank")]
        self.assertEqual(len(banks), 2)
        for bank in banks:
            for idx, cell in enumerate(bank.shapes):
                blade = next(s for s in cell.shapes if s.name == "Switch blade")
                self.assertEqual(blade.begin_x == blade.end_x, bool(vco.CODE & (1 << idx)))
