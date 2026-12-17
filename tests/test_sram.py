"""Checks on the SRAM cell, matched-transfer construction and transient sequence."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/ic-paper-figures/scripts"))

import sram  # noqa: E402
from symbols import canvas  # noqa: E402
from check_wiring import audit  # noqa: E402


class SRAMTests(unittest.TestCase):
    def test_cell_feedback_and_column(self):
        _, root = canvas(260)
        spec = sram._cell(root)
        self.assertEqual(audit(spec), [])
        nets = spec["expected"]
        self.assertEqual([nets[f"Equalizer.{k}"] for k in "SGD"], ["BL", "PRE", "BLB"])
        for bit, node, partner, column in [(1, "Q", "QB", "BL"), (2, "QB", "Q", "BLB")]:
            for device in ("Pull-up", "Pull-down"):
                self.assertEqual(nets[f"{device} {bit}.G"], partner)
                self.assertEqual(nets[f"{device} {bit}.D"], node)
            self.assertEqual([nets[f"Access {bit}.{k}"] for k in "SGD"], [node, "WL", column])
        # A junction at the bare crossing of the two feedback nets is a short.
        spec["dots"].append((119, 130))
        self.assertTrue(any("short" in err for err in audit(spec)))

    def test_square_fits_both_curves(self):
        for read, target in [(False, 354), (True, 178)]:
            x, y, side = sram.margin_square(read)
            self.assertEqual(round(side * 1000), target)
            self.assertAlmostEqual(sram.vtc(x + side, read), y + side, places=7)
            self.assertAlmostEqual(sram.vtc(y, read), x, places=7)
            # Search the entire upper lobe on an independent 5 mV grid.
            # Each candidate has its lower left on the reflected curve and
            # its upper right on the direct curve.
            grid = [(v / 200, sram.vtc(v / 200, read)) for v in range(201)]
            best = max(min(u - b, v - a) for u, v in grid for a, b in grid if a > b and v > u)
            self.assertLessEqual(best, side + 1e-6)
            self.assertLess(side - best, 0.01)

    def test_read_then_write(self):
        for samples_per_ps in (5, 20):
            wave = sram.trajectory(samples_per_ps)
            self.assertEqual(len(wave), 601)
            for t, q, qb, bl, blb in wave:
                self.assertTrue(0 <= min(q, qb, bl, blb) <= max(q, qb, bl, blb) <= 1)
                if sram.active(t, sram.PRE):
                    self.assertFalse(sram.active(t, sram.WL + sram.WE))
                if sram.active(t, sram.SE):
                    self.assertTrue(sram.active(t, sram.WL))
                    self.assertFalse(sram.active(t, sram.WE))
                    self.assertLess(q, qb)
                    self.assertLess(bl, blb)
            _, _, _, bl, blb = wave[sram.SE[0][0]]
            self.assertEqual(round(1000 * (blb - bl)), 174)
            self.assertEqual(round(1000 * max(row[1] for row in wave[120:250])), 150)
            self.assertEqual([t for t, q, qb, _, _ in wave if q > qb][0], 424)
            self.assertGreater(wave[-1][1], 0.9999)
            self.assertLess(wave[-1][2], 0.0001)
