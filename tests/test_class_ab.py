"""Class-AB driver model and Miller pole checks."""

import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/ic-paper-figures/scripts"))
import class_ab as ab  # noqa: E402
import analog  # noqa: E402


class OutputStageTests(unittest.TestCase):
    def test_source_degeneration(self):
        for vx in range(480, 1321, 20):
            ip, inn = ab.branches(vx)
            self.assertEqual((inn, ip), ab.branches(1800 - vx))
            for current, drive in [(ip, 1800 - vx), (inn, vx)]:
                self.assertAlmostEqual(
                    current, 30 * (max(0, drive - 600 - current * 2) / 240) ** 2
                )
        self.assertAlmostEqual(ab.branches(900)[0], 30)
        self.assertAlmostEqual(ab.branches(480)[0], 120)
        self.assertEqual(ab.branches(480)[1], 0)

    def test_periodic_kcl(self):
        trace = ab.response(2048)
        self.assertAlmostEqual(trace[0][1], trace[-1][1])
        for i in range(1, 2048, 23):
            t, v = trace[i]
            self.assertAlmostEqual(v, -trace[(i + 1024) % 2048][1])
            dt = trace[i + 1][0] - trace[i - 1][0]
            dv = trace[i + 1][1] - trace[i - 1][1]
            dx = ab.drive(t + dt / 2) - ab.drive(t - dt / 2)
            ip, inn = ab.branches(ab.drive(t))
            self.assertAlmostEqual((6 * dv - 0.2 * dx) / dt + v / 500, ip - inn, delta=0.001)
        self.assertAlmostEqual(ab.response()[32][1], trace[512][1], delta=0.001)

    def test_miller_poles(self):
        self.assertAlmostEqual(analog.poles(0)[0], 1 / (2 * math.pi * 50000 * 5e-12))
        self.assertAlmostEqual(analog.poles(0)[1], 1 / (2 * math.pi * 100000 * 0.2e-12))
        previous = (math.inf, 0)
        for i in range(61):
            cc = 2e-12 * i / 60
            f1, f2 = analog.poles(cc)
            self.assertLess(f1, previous[0])
            self.assertGreater(f2, previous[1])
            for f in (1e4, 1e6, 1e8):
                h = (
                    500
                    * (1 - 2j * math.pi * f * cc / 1e-3)
                    / ((1 + 1j * f / f1) * (1 + 1j * f / f2))
                )
                self.assertAlmostEqual(h, analog.transfer(f, cc))
            previous = f1, f2
