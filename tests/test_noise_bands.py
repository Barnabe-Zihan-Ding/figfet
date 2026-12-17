"""Check continuous SSB band contributions against independent power integrals."""

import csv
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/figfet/scripts"
sys.path.insert(0, str(SCRIPTS))
import vco  # noqa: E402
from evidence import analyze  # noqa: E402
from publish import comparison  # noqa: E402


class NoiseBands(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "noise.csv"
        self.cfg = dict(
            csv=self.path.name,
            x="offset_hz",
            y="noise_dbc_hz",
            units=dict(offset_hz="Hz", noise_dbc_hz="dBc/Hz"),
            analysis="phase_noise",
            source="synthetic model",
            spur_policy="continuous_only",
            carrier_hz=1e9,
        )
        self.write_density((f, 1e-12) for f in (1e5, 1e6, 1e7))

    def write_density(self, samples):
        with self.path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow([self.cfg["x"], self.cfg["y"]])
            for offset, density in samples:
                writer.writerow([offset, 10 * math.log10(density)])

    def record(self, **kwargs):
        return analyze(self.path, dict(self.cfg, **kwargs))

    def test_flat_spectrum_divides_by_linear_bandwidth(self):
        m = self.record(band_edges_hz="decades").metrics
        total = math.sqrt(2 * 1e-12 * (1e7 - 1e5)) / (math.tau * 1e9)
        self.assertAlmostEqual(m["jitter_s"] / total, 1)
        for i, (low, high, fraction) in enumerate(
            [(1e5, 1e6, 1 / 11), (1e6, 1e7, 10 / 11)], 1
        ):
            key = f"band_{i}_"
            self.assertEqual(m[key + "low_hz"], low)
            self.assertEqual(m[key + "high_hz"], high)
            self.assertAlmostEqual(m[key + "variance_pct"], 100 * fraction)
            self.assertAlmostEqual(m[key + "jitter_s"] / total, math.sqrt(fraction))
        self.assertEqual(m["dominant_low_hz"], 1e6)
        self.assertEqual(m["dominant_high_hz"], 1e7)
        self.assertAlmostEqual(m["dominant_variance_pct"], 1000 / 11)

    def test_interpolated_limits_and_split_in_linear_density(self):
        # A triangular density peaked at 5 Hz. Twice the linear areas over
        # [2, 4] and [4, 8] are 12 and 30 in units of 1e-12, respectively.
        self.write_density([(1, 1e-12), (5, 5e-12), (9, 1e-12)])
        total = math.sqrt(42e-12) / (math.tau * 1e9)
        limits = dict(start=2, stop=8)
        plain = self.record(**limits)
        self.assertAlmostEqual(plain.metrics["jitter_s"] / total, 1)
        for options in ({}, limits):
            with self.subTest(options=options):
                r = self.record(band_edges_hz=[2, 4, 8], **options)
                m = r.metrics
                self.assertAlmostEqual(m["jitter_s"] / total, 1)
                self.assertAlmostEqual(m["band_1_variance_pct"], 100 * 12 / 42)
                self.assertAlmostEqual(m["band_2_variance_pct"], 100 * 30 / 42)
                self.assertEqual((r.panels[1].x[0], r.panels[1].x[-1]), (2, 8))

    def test_equal_top_bands_have_no_unique_winner(self):
        m = self.record(band_edges_hz=[1e5, 2e5, 4e5, 6e5]).metrics
        self.assertAlmostEqual(m["band_2_variance_pct"], 40)
        self.assertAlmostEqual(m["band_3_variance_pct"], 40)
        for key in ("dominant_low_hz", "dominant_high_hz", "dominant_variance_pct"):
            self.assertIsNone(m.get(key))

    def test_relative_shares_without_carrier(self):
        del self.cfg["carrier_hz"]
        r = self.record(band_edges_hz=[1e5, 1e6, 1e7])
        self.assertFalse(any(key.endswith("jitter_s") for key in r.metrics))
        self.assertAlmostEqual(r.metrics["band_1_variance_pct"], 100 / 11)
        cumulative = r.panels[1]
        self.assertEqual(cumulative.yu, "%")
        self.assertAlmostEqual(cumulative.y[0], 0)
        self.assertAlmostEqual(cumulative.y[cumulative.x.index(1e6)], 100 / 11)
        self.assertAlmostEqual(cumulative.y[-1], 100)

    def test_invalid_definitions(self):
        for changes in (
            dict(start=1e5),
            dict(stop=1e7),
            dict(start=1e4, stop=1e6),
            dict(start=1e5, stop=1e8),
            dict(start=1e6, stop=1e6),
            dict(start=1e6, stop=1e5),
            dict(start=2e5, stop=1e7, band_edges_hz=[1e5, 1e6, 1e7]),
            dict(start=1e5, stop=5e6, band_edges_hz=[1e5, 1e6, 1e7]),
            dict(band_edges_hz=[1e4, 1e6, 1e7]),
            dict(band_edges_hz=[1e5, 1e6, 1e8]),
            dict(band_edges_hz=[1e5, 1e6, 1e6, 1e7]),
            dict(band_edges_hz=[1e5, 1e6, 2e5, 1e7]),
            dict(band_edges_hz="octaves"),
            dict(band_edges_hz="decades", spur_policy="with_spurs"),
            dict(carrier_hz=0),
            dict(carrier_hz=-1),
            dict(carrier_hz=True),
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.record(**changes)
        del self.cfg["spur_policy"]
        with self.assertRaises(ValueError):
            self.record(band_edges_hz="decades")

    def test_sparse_steep_spectrum_flags_integration_risk(self):
        self.write_density((f, vco.ssb(f)) for f in (1e3, 1e5, 1e7))
        r = self.record(carrier_hz=vco.frequency(), band_edges_hz="decades")
        self.assertTrue(r.withheld)

    def test_dense_vco_subband_matches_closed_form(self):
        frequencies = (10 ** (3 + i / 200) for i in range(1001))
        self.write_density((f, vco.ssb(f)) for f in frequencies)
        low, high = vco.BAND
        m = self.record(
            start=low, stop=high, carrier_hz=vco.frequency(), band_edges_hz="decades"
        ).metrics
        self.assertAlmostEqual(m["jitter_s"] / vco.jitter(), 1, delta=1e-4)
        expected = 100 * (vco.jitter(low, 1e6) / vco.jitter()) ** 2
        self.assertAlmostEqual(m["dominant_variance_pct"], expected, delta=0.001)
        self.assertEqual((m["dominant_low_hz"], m["dominant_high_hz"]), (low, 1e6))

    def test_comparison_requires_matching_internal_edges(self):
        def run(voltage, split):
            self.write_density((f, voltage * 1e-12) for f in (1e5, 1e6, 1e7))
            return self.record(
                conditions=dict(supply_v=voltage), band_edges_hz=[1e5, split, 1e7]
            )

        a = run(1.0, 1e6)
        comparison([a, run(1.2, 1e6)], "supply_v")
        with self.assertRaises(ValueError):
            comparison([a, run(1.2, 2e6)], "supply_v")

    def test_panel_b_reports_selected_limits_and_metric_units(self):
        self.write_density((f, f * 1e-15) for f in range(100, 901, 10))
        spec = self.root / "record.json"
        spec.write_text(json.dumps(dict(self.cfg, band_edges_hz=[123, 400, 789])))
        out = self.root / "panel"
        subprocess.run(
            [sys.executable, "-B", SCRIPTS / "publish.py", spec, out, "--panel", "b"],
            check=True,
            stdout=subprocess.PIPE,
        )
        with (out / "metrics.csv").open(encoding="utf-8", newline="") as stream:
            units = {row["metric"]: row["unit"] for row in csv.DictReader(stream)}
        for key in ("band_1_low_hz", "band_2_high_hz", "dominant_low_hz"):
            self.assertEqual(units[key], "Hz")
        self.assertEqual(units["band_1_variance_pct"], "%")
        self.assertEqual(units["dominant_variance_pct"], "%")
        self.assertEqual(units["band_2_jitter_s"], "s")
        self.assertEqual(units["jitter_s"], "s")
        self.assertEqual(units["p2p"], "dB")
        caption = (out / "caption.txt").read_text(encoding="utf-8")
        self.assertIn("123", caption)
        self.assertIn("789", caption)
        state = json.loads((out / "figure.json").read_text(encoding="utf-8"))
        views = state["records"][0]["views"]
        self.assertEqual([view["id"] for view in views], ["panel.1"])
        self.assertIn(views[0]["text"], caption)
