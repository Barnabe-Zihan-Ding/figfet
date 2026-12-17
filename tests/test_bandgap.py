"""Check bandgap connectivity and replay the illustrative simulation."""

from pathlib import Path
import shutil
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/figfet/scripts"))
import bandgap as bg  # noqa: E402
from check_wiring import audit  # noqa: E402

DECK = Path(bg.__file__).with_suffix(".cir")

from sample_bandgap import MARKERS, simulate  # noqa: E402


class BandgapTest(unittest.TestCase):
    def test_schematic_against_spice(self):
        prs, spec = bg.bandgap()
        self.assertEqual(audit(spec), [])
        expected = {"VDD.L": "dd", "VDD.R": "dd", "GND": "0", "REF": "ref"}
        for line in DECK.read_text().splitlines():
            key, *args = line.split()
            if key.startswith("M"):
                drain, gate, source, body, *_ = args
                self.assertEqual(body, source)
                expected.update({key + ".D": drain, key + ".G": gate, key + ".S": source})
            elif key.startswith("Q"):
                c, b, e, model, area = args
                self.assertEqual((model, area), ("unit", "8" if key == "Q2" else "1"))
                expected.update({key + ".C": c, key + ".B": b, key + ".E": e})
            elif key.startswith("R"):
                high, low, value = args
                self.assertEqual(
                    float(value.removesuffix("k")) * 1000, bg.R1 if key == "R1" else bg.R2
                )
                expected.update({key + ".H": high, key + ".L": low})
            elif key == "E1":
                output, ref, plus, minus, gain = args
                self.assertEqual((ref, gain), ("0", "1e6"))
                expected.update({"A1.OUT": output, "A1.PLUS": plus, "A1.MINUS": minus})
        self.assertEqual(spec["expected"], expected)
        group = next(obj for obj in prs.slides[0].shapes[0].shapes if obj.name == "Conductors")
        wires, dots = [], []

        def pt(*coords):
            return tuple(round(x / 25400) for x in coords)

        for obj in group.shapes:
            if obj.name == "Conductor":
                wires.append([pt(obj.begin_x, obj.begin_y), pt(obj.end_x, obj.end_y)])
            elif obj.name == "Junction":
                dots.append(pt(obj.left + obj.width / 2, obj.top + obj.height / 2))
        self.assertEqual(
            audit(dict(expected=expected, pins=spec["pins"], wires=wires, dots=dots)), []
        )
        # A spurious dot where the PMOS source crosses the gate bus shorts both.
        self.assertTrue(any("short" in e for e in audit({**spec, "dots": dots + [(126, 27)]})))

    def test_curvature_and_markers(self):
        series = [bg.terms(t) for t in range(-40, 126)]
        voltage = list(map(sum, series))
        self.assertAlmostEqual(max(voltage) - min(voltage), 1.904e-3, delta=1e-6)
        for (a, b), (c, d) in zip(series, series[1:]):
            self.assertGreater(a, c)
            self.assertLess(b, d)
        self.assertEqual([t for t, _, _ in bg.samples()], list(MARKERS))
        for t, eb, ir in bg.samples():
            a, b = bg.terms(t)
            self.assertAlmostEqual(eb, a, delta=2e-6)
            self.assertAlmostEqual(ir, b, delta=15e-6)

    @unittest.skipUnless(shutil.which("ngspice"), "ngspice required for the independent DC sweep")
    def test_dc(self):
        markers = {t: (a, b) for t, a, b in bg.samples()}
        for t, x, y, e2, e3, ref, gate, supply in simulate():
            current = -supply / 3
            self.assertGreater(current, 7e-6)
            # A larger current increases VY−VX, raising the gate to reduce current.
            self.assertAlmostEqual((y - x) * 1e6, gate, delta=2e-5)
            self.assertGreater(gate, 0)
            self.assertLess(gate, 1.8)
            self.assertAlmostEqual((y - e2) / bg.R1, current, delta=2e-12)
            self.assertAlmostEqual((ref - e3) / bg.R2, current, delta=2e-12)
            self.assertAlmostEqual(x, e3, delta=1e-7)
            self.assertAlmostEqual(x - e2, bg.ptat(t), delta=1e-6)
            self.assertAlmostEqual(ref, sum(bg.terms(t)), delta=15e-6)
            if t in markers:
                self.assertAlmostEqual(e3, markers[t][0], delta=1e-7)
                self.assertAlmostEqual(ref - e3, markers[t][1], delta=1e-7)


if __name__ == "__main__":
    unittest.main()
