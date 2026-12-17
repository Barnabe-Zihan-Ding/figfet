"""Exercise calculations separately from generated native marks."""

from pathlib import Path
import json
import math
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "research/transfer"
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
from evidence import (
    analyze,
    read_table,
    suggest,
    paired,
    settled,
    spectrum,
    integrate_noise,
    cross,
)  # noqa: E402
from publish import build, record  # noqa: E402
from paper_plot import chart, simplify  # noqa: E402
from native_page import read_page  # noqa: E402


class Analysis(unittest.TestCase):
    def test_table(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "data.tsv"
            p.write_text("time_s\tvout_v\n0\t0\n1\t1")
            table, h = read_table(p)
            self.assertEqual(suggest(table)[0]["fields"]["analysis"], "transient")
            p.write_text("time_s\tvout_v\n0\t0\n1\tnan")
            with self.assertRaisesRegex(ValueError, "source hash"):
                read_table(p, h)
            with self.assertRaisesRegex(ValueError, "units"):
                analyze(p, dict(x="time_s", y="vout_v"))
            with self.assertRaisesRegex(ValueError, "invalid value"):
                analyze(
                    p,
                    dict(
                        x="time_s",
                        y="vout_v",
                        units={"time_s": "s", "vout_v": "V"},
                        source="test",
                        analysis="transient",
                    ),
                )
            for bad in ("t,t\n0,0\n1,1", "t,y\n0,0\n1", "t,y\n0,0"):
                p.write_text(bad)
                with self.assertRaises(ValueError):
                    read_table(p)

    def test_unequal_bands_and_trigger_units(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "noise.csv"
            cfg = dict(
                x="f",
                y="L",
                units=dict(f="Hz", L="dBc/Hz"),
                source="simulation",
                analysis="phase_noise",
                carrier_hz="1e9",
                spur_policy="continuous_only",
            )
            records = []
            for i in (10, 100):
                p.write_text(f"f,L\n1,-100\n{i},-100")
                records.append(analyze(p, dict(cfg, conditions={"load": i})))
            with self.assertRaisesRegex(ValueError, "ranges"):
                build(records, Path(temp) / "match", keys=["A", "B"], factor="load")
            p.write_text("t,v,i\n0,1,0\n1,0.5,0.001")
            d = analyze(
                p,
                dict(
                    x="t",
                    y="v",
                    trigger="i",
                    analysis="transient",
                    source="example",
                    units={"t": "s", "v": "V", "i": "A"},
                ),
            )
            case = Path(temp) / "out"
            build([d], case)
            self.assertIn("trigger_p2p,0.001,A", (case / "metrics.csv").read_text())

    def test_reentry(self):
        for y, expect in [([1, 1, 0, 1, 1], 3), ([1, 1, 1, 1, 0], None), ([1] * 5, 0)]:
            self.assertEqual(
                settled(list(range(5)), y, 0, 4, 1, 0.01)["settling_s"], expect
            )
        with self.assertRaises(ValueError):
            settled([0, 1, 2], [1, 1, 1], 0, 1.9, 1, 0.01)

    def test_coherent_power(self):
        x = [i / 1024 for i in range(1024)]
        y = [
            0.4 + math.cos(math.tau * 67 * t) + 0.01 * math.cos(math.tau * 133 * t)
            for t in x
        ]
        f, z, m = spectrum(x, y, 1024, 67)
        self.assertEqual(m["spur_hz"], 133)
        self.assertAlmostEqual(m["sfdr_db"], 40)
        self.assertAlmostEqual(m["sndr_db"], 40)
        self.assertEqual(f[z.index(max(z))], 67)
        for n, rate, tone in [(1024, 1024, 67.5), (900, 1024, 67), (1024, 512, 67)]:
            with self.assertRaises(ValueError):
                spectrum(x[:n], y[:n], rate, tone)

    def test_wrong_carrier_and_tick_rounding(self):
        x = [i / 64 for i in range(64)]
        with self.assertRaisesRegex(ValueError, "dominant"):
            spectrum(x, [math.sin(math.tau * 5 * t) for t in x], 64, 4)
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "gain.csv"
            p.write_text("x,y\n1e9,1\n1.00001e9,0\n1.00002e9,-1")
            cfg = dict(
                x="x",
                y="y",
                units={"x": "Hz", "y": "dB"},
                source="example",
                analysis="ac",
            )
            with self.assertRaisesRegex(ValueError, "tick ambiguity"):
                chart([analyze(p, cfg)])

    def test_noise(self):
        j = integrate_noise([1, 10, 101], [-100] * 3, 1e9, "continuous_only")
        self.assertAlmostEqual(j[-1] * 1e15, math.sqrt(2e-8) * 1e6 / math.tau)
        with self.assertRaises(ValueError):
            integrate_noise([1, 2], [-100, -100], 1e9, "with_spurs")
        self.assertEqual(len(cross([1, 2, 3], [10, -1, 1])), 2)

    def test_power_and_statistics(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "data.csv"
            p.write_text("x,y,p\n1,1,2\n2,2,3\n3,2,4")
            cfg = dict(
                x="x",
                y="y",
                pin_w="p",
                units={"x": "A", "y": "W", "p": "W"},
                source="example",
            )
            power = analyze(p, dict(cfg, analysis="power"))
            self.assertAlmostEqual(power.metrics["peak_pct"], 200 / 3)
            stats = analyze(p, dict(cfg, analysis="statistics"))
            self.assertAlmostEqual(stats.metrics["sigma"], 1 / math.sqrt(3))
            self.assertEqual(stats.panels[0].y[-1], 100)
            sweep = analyze(
                p, dict(cfg, analysis="sweep", xlabel="Load", ylabel="Output")
            )
            for trial in (sweep, stats, power):
                chart([trial])
            p.write_text("x,y,p\n1,1,2\n2,6,3")
            with self.assertRaisesRegex(ValueError, "power"):
                analyze(p, dict(cfg, analysis="power"))

    def test_no_lost_peaks(self):
        pts = [
            (i / 1000, 1 if i == 991 else -5 if i == 990 else 0) for i in range(3000)
        ]
        q = simplify(pts)
        self.assertEqual([p for p in q if p[1]], pts[990:992])
        self.assertEqual([q[0], q[-1]], [pts[0], pts[-1]])


class Transfer(unittest.TestCase):
    def test_crossings_and_wrong_sign(self):
        truth = json.loads((FIX / "report.json").read_text())
        for variant in ("nominal", "loaded", "reversed"):
            r = record(FIX / (variant + ".json"))
            self.assertTrue(
                math.isclose(
                    r.metrics["unity_hz"],
                    truth[variant]["solver_cross_hz"],
                    rel_tol=2e-6,
                )
            )
        with self.assertRaisesRegex(ValueError, "polarity"):
            analyze(FIX / "reversed.csv", dict(r.config, expected_sign=1))

    def test_thresholds_and_plot(self):
        a, b, c = (
            record(FIX / (name + ".json")) for name in ("nominal", "loaded", "reversed")
        )
        self.assertTrue(paired(a.config, b.config, "load_f"))
        with self.assertRaises(ValueError):
            paired(b.config, c.config, "load_f")
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "plot"
            state = build(
                [a, b],
                out,
                width="transactions",
                factor="load_f",
                keys=["2 pF", "8 pF"],
            )
            size, marks = read_page(out / "figure.pptx", state["settings"]["width_mm"])
            self.assertAlmostEqual(size[0], 7.16 * 72, places=3)
            for key in ("panel.0", "panel.1"):
                series = [m for m in marks if m.groups[-1] == key]
                frame = next(m for m in series if m.name == "Frame")
                curves = [m for m in series if m.name.startswith("trace.")]
                self.assertEqual(len(curves), 2)
                for m in curves:
                    self.assertAlmostEqual(m.box[0], frame.box[0], places=3)
                    self.assertAlmostEqual(m.box[2], frame.box[2], places=3)
                    self.assertTrue(frame.box[1] <= m.box[1] < m.box[3] <= frame.box[3])
            self.assertIn("19.22 MHz", (out / "caption.txt").read_text())
            with self.assertRaises(FileExistsError):
                build([a], out)
            state = build([b], out / "only", only=1)
            self.assertEqual(len(state["records"][0]["views"]), 1)
            self.assertNotIn("Gain (", (out / "only/caption.txt").read_text())
