"""Check mixer connectivity and replay the illustrative simulation."""

import cmath
import json
import math
from pathlib import Path
import shutil
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/figfet/scripts"))
from check_wiring import audit  # noqa: E402
import mixer  # noqa: E402

HERE = Path(mixer.__file__).parent
DECK = HERE / "mixer.cir"

from sample_mixer import N, tone, simulate, samples  # noqa: E402


class MixerTest(unittest.TestCase):
    def test_nets(self):
        _, spec = mixer.mixer()
        self.assertEqual(audit(spec), [])
        expected = {}
        for row in DECK.read_text().splitlines():
            if row.startswith("M"):
                m, d, g, s, b, *_ = row.split()
                self.assertEqual(b, "0")
                expected.update({m + ".D": d, m + ".G": g, m + ".S": s})
            elif row.startswith(("I", "R")):
                obj, a, b, _ = row.split()
                expected.update({obj + ".H": a, obj + ".L": b})
        self.assertEqual(
            expected,
            {
                k: v
                for k, v in spec["expected"].items()
                if k.startswith(("M", "R1.", "R2.", "I0."))
            },
        )

        # A dot would short the two output buses at this crossing.
        self.assertTrue(
            any("short" in e for e in audit(dict(spec, dots=spec["dots"] + [[156, 78]])))
        )

    def test_saved_data(self):
        data = json.loads((HERE / "mixer_samples.json").read_text())
        self.assertEqual(len(data["vo_mv"]), N + 1)
        self.assertEqual(len(data["peak_mv"]), 65)
        for k in ("lop_v", "lon_v", "i3_ua", "i4_ua"):
            self.assertEqual(len(data[k]), 201)
        self.assertAlmostEqual(data["rf_peak_mv"][0], 20, places=2)
        self.assertAlmostEqual(data["peak_mv"][0], 63.27, places=2)
        self.assertAlmostEqual(data["peak_mv"][20], 63.27, places=2)
        self.assertAlmostEqual(
            20 * math.log10(data["peak_mv"][0] / data["rf_peak_mv"][0]), 10, places=2
        )
        # The record includes the endpoint for drawing only. Check all shown bins
        # from the stored output without needing a SPICE installation.
        y = data["vo_mv"][:-1]
        z = 2 / len(y) * sum(v * cmath.exp(-1j * math.tau * i / len(y)) for i, v in enumerate(y))
        for k, v in enumerate(data["peak_mv"], 1):
            self.assertAlmostEqual(abs(tone(y, k)), v, places=4)
        self.assertAlmostEqual(cmath.phase(z), data["phase_rad"][0], places=4)

    @unittest.skipUnless(shutil.which("ngspice"), "optional ngspice not installed")
    def test_transient(self):
        cols = simulate()
        _, p, n, lp, ln, on, op, i1, i2, i3, i4, i5, i6 = cols
        for j in range(N):
            self.assertAlmostEqual(i1[j] + i2[j], 200e-6, delta=1e-9)
            self.assertAlmostEqual(i1[j], i3[j] + i4[j], delta=1e-9)
            self.assertAlmostEqual(i2[j], i5[j] + i6[j], delta=1e-9)
            if abs(lp[j] - ln[j]) > 0.3 and abs(p[j] - n[j]) > 0.001:
                self.assertEqual(i3[j] > i4[j], lp[j] > ln[j])
                self.assertEqual(i6[j] > i5[j], lp[j] > ln[j])
                self.assertGreater((p[j] - n[j]) * (lp[j] - ln[j]) * (op[j] - on[j]), 0)
        result = samples(cols)
        data = json.loads((HERE / "mixer_samples.json").read_text())
        self.assertEqual(data.keys(), result.keys())
        for k, values in result.items():
            self.assertEqual(len(values), len(data[k]))
            for a, b in zip(values, data[k]):
                self.assertAlmostEqual(a, b, delta=0.0005, msg=k)


if __name__ == "__main__":
    unittest.main()
