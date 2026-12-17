"""Independent geometry, SPICE terminal order and transient checks."""

from pathlib import Path
import shutil
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
import shifter as sh  # noqa: E402
from check_wiring import audit  # noqa: E402
from sample_shifter import crossings, simulate  # noqa: E402


def _node(name):
    return "0" if name.startswith("G") else name


class ShifterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deck, cls.spec = sh.shifter()

    def test_routes(self):
        self.assertEqual(audit(self.spec), [])
        for a, b, x in self.spec["mirrors"]:
            left, y = self.spec["pins"][a]
            self.assertEqual(self.spec["pins"][b], (2 * x - left, y))
        # A junction at the bare feedback crossing shorts X to Y.
        corrupted = dict(self.spec, dots=self.spec["dots"] + [(118, 71)])
        self.assertTrue(any("short" in err for err in audit(corrupted)))

    def test_deck_matches_drawing(self):
        pins = self.spec["pins"]
        expected = self.spec["expected"]
        devices = set()
        deck = Path(sh.__file__).with_name("shifter.cir")
        for line in deck.read_text(encoding="utf-8").splitlines():
            if line.startswith("M"):
                name, d, g, s, b, model, *_ = line.split()
                devices.add(name)
                self.assertEqual(
                    tuple(_node(expected[f"{name}.{terminal}"]) for terminal in "DGS"), (d, g, s)
                )
                self.assertEqual(s, b)
                self.assertEqual(
                    model, "P" if pins[name + ".S"][1] < pins[name + ".D"][1] else "N"
                )
            if line.startswith("CL "):
                self.assertEqual(
                    [_node(expected["CL." + p]) for p in ("1", "2")], line.split()[1:3]
                )
        self.assertEqual(devices, set(sh.DGS))

    def test_transient(self):
        data = sh.DATA
        edge = data["crossings_ps"]
        for k, trace in data["waveforms"].items():
            high = 0.9 if k in ("IN", "B") else 1.8
            polarity = 1 if k in ("IN", "Y", "OUT") else -1
            self.assertTrue(all(b[0] > a[0] for a, b in zip(trace, trace[1:])))
            self.assertTrue(all(-0.001 <= v <= high + 0.001 for t, v in trace))
            self.assertAlmostEqual(
                sh._slice(k, 0, 900)[-1][1] - trace[0][1], high * polarity, delta=0.005
            )
            times = crossings(trace, 1, high / 2)
            self.assertEqual(len(times), 2)
            for t, nom in zip(times, edge[k]):
                self.assertAlmostEqual(t, nom, delta=0.03)
        # Direct path discharges X. Reverse path first charges B, then Y falls.
        self.assertLess(edge["IN"][0], edge["X"][0])
        self.assertLess(edge["X"][0], edge["OUT"][0])
        falling = [edge[k][1] for k in ("IN", "B", "Y", "X", "OUT")]
        self.assertEqual(falling, sorted(falling))

    def test_load_sweep(self):
        sweep = sh.DATA["delay_ps"]
        self.assertEqual([row[0] for row in sweep], [5, 10, 20, 30, 40, 50, 60, 70, 80])
        self.assertTrue(all(0 < low_high < high_low for _, low_high, high_low in sweep))
        for idx in (0, 1):
            values = [row[idx + 1] for row in sweep]
            self.assertTrue(all(a < b for a, b in zip(values, values[1:])))
            edges = sh.DATA["crossings_ps"]
            self.assertAlmostEqual(values[2], edges["OUT"][idx] - edges["IN"][idx], delta=0.00002)

    @unittest.skipUnless(shutil.which("ngspice"), "optional ngspice replay")
    def test_ngspice_replay(self):
        fresh = simulate()
        for simulated, stored in zip(fresh["delay_ps"], sh.DATA["delay_ps"]):
            self.assertEqual(simulated[0], stored[0])
            for x, y in zip(simulated[1:], stored[1:]):
                self.assertAlmostEqual(x, y, delta=0.05)
        for k, trace in fresh["waveforms"].items():
            for t, v in trace:
                self.assertAlmostEqual(v, sh._slice(k, t, t)[0][1], delta=0.002)
