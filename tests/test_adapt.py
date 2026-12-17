"""Falsifiable checks for the two parameter changes in the v2.2 stress study."""

import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

S = Path(__file__).resolve().parents[1] / "skills/figfet/scripts"
sys.path.insert(0, str(S))
import bandgap  # noqa: E402
import mixer  # noqa: E402
from native_page import read_page  # noqa: E402
from study_refresh import refresh  # noqa: E402
from study_sources import configured, parameter, run  # noqa: E402


class AdaptationTests(unittest.TestCase):
    def test_reject_unreviewed_decks_before_running(self):
        with patch("study_sources.subprocess.run") as simulate:
            for name, case in (("mixer", 85), ("bandgap", 60.0), ("bandgap", 52.03)):
                with self.assertRaises(ValueError):
                    configured(name, case)
            source, _ = configured("mixer")
            with self.assertRaisesRegex(ValueError, "inconsistent"):
                run("mixer", source.replace("100Meg", "90Meg", 1))
            with self.assertRaisesRegex(ValueError, "outside"):
                run("mixer", source.replace("quit", "echo unexpected\nquit"))
            simulate.assert_not_called()

    def test_deck_only_changes_block_stale_samples(self):
        with patch("mixer.configured", return_value=configured("mixer", 90)):
            with self.assertRaisesRegex(ValueError, "LO disagree"):
                mixer.mixer()
        with patch("bandgap.configured", return_value=configured("bandgap", 51)):
            with self.assertRaisesRegex(ValueError, "disagree with R2"):
                bandgap.bandgap()
        cache = json.loads((S / "mixer_samples.json").read_text())
        cache["peak_mv"][19] += 5
        with self.assertRaisesRegex(ValueError, "200 MHz"):
            mixer.validate(cache, 100)

    def test_dc_range_contains_every_temperature(self):
        for r2 in range(50000, 56001, 100):
            values = [sum(bandgap.terms(t, r2)) * 1000 for t in range(-40, 126)]
            ticks = bandgap._range(values)
            self.assertEqual(len(ticks), 7)
            self.assertGreater(min(values), ticks[0])
            self.assertLess(max(values), ticks[-1])

    def run_study(self, name, value):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name) / name
        report = refresh(name, folder, value)
        self.assertEqual(report, json.loads((folder / "study.json").read_text()))
        for filename, digest in report["sha256"].items():
            self.assertEqual(sha256((folder / filename).read_bytes()).hexdigest(), digest)
        self.assertEqual(parameter(name, (folder / f"{name}.cir").read_text()), value)
        with self.assertRaises(FileExistsError):
            refresh(name, folder, value)
        with (folder / "raw.csv").open(newline="") as f:
            data = list(csv.DictReader(f))
        _, marks = read_page(folder / f"{name}.pptx")
        return report, data, marks

    @unittest.skipUnless(shutil.which("ngspice"), "optional ngspice not installed")
    def test_moving_products_from_raw_record(self):
        for lo in (90, 80):
            with self.subTest(lo=lo):
                report, rows, marks = self.run_study("mixer", lo)
                self.assertEqual(len(rows), 4001)
                t = [float(r["time_s"]) for r in rows[:-1]]
                v = [float(r["op_v"]) - float(r["on_v"]) for r in rows[:-1]]

                # Compute from the raw time stamps without the generator's DFT helper.
                def peak(mhz):
                    vals = [
                        math.fsum(x * fun(math.tau * mhz * 1e6 * s) for s, x in zip(t, v))
                        for fun in (math.sin, math.cos)
                    ]
                    return 2000 * math.hypot(*vals) / len(v)

                target = max(range(10, 51, 10), key=peak)
                self.assertEqual(target, 110 - lo)
                self.assertEqual(report["metrics"]["if_mhz"], target)
                self.assertAlmostEqual(report["metrics"]["if_peak_mv"], peak(target), places=5)
                texts = {m.text for m in marks}
                for f in (target, 110 + lo, 3 * lo - 110, 3 * lo + 110):
                    self.assertIn(f"{f} MHz", texts)
                self.assertIn(f"fLO = {lo} MHz", texts)
                self.assertNotIn("10 MHz", texts)
                self.assertTrue(any(m.name == f"{target} MHz component" for m in marks))
                self.assertIn(f"{target} MHz", report["caption"])
                self.assertAlmostEqual(report["conditions"]["steering_window_ns"], 2000 / lo)

    @unittest.skipUnless(shutil.which("ngspice"), "optional ngspice not installed")
    def test_dc_refresh_uses_full_sweep(self):
        report, rows, marks = self.run_study("bandgap", 51)
        self.assertEqual(len(rows), 166)
        refs = [float(row["vref_v"]) for row in rows]
        sim = (max(refs) - min(refs)) * 1000
        self.assertAlmostEqual(sim, 11.0464, delta=0.001)
        self.assertAlmostEqual(report["metrics"]["simulated_peak_to_peak_mv"], sim)
        # Independently vary the resistor term only. It does not set the PTAT current.
        ideal = [eb + ir * 51 / 53.1 for eb, ir in map(bandgap.terms, range(-40, 126))]
        span = (max(ideal) - min(ideal)) * 1000
        self.assertAlmostEqual(report["metrics"]["analytic_peak_to_peak_mv"], span)
        texts = {m.text for m in marks}
        self.assertIn("51 kΩ", texts)
        self.assertIn(f"{span:.2f} mV p-p (analytic)", texts)
        self.assertFalse(texts.intersection({"53.1 kΩ", "1.90 mV peak to peak"}))
