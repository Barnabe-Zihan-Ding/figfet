"""Read settling coordinates back from native plots at publication scale."""

from copy import deepcopy
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
from colors import BLUE, GREY, INK, RED  # noqa: E402
from native_page import read_page  # noqa: E402
from publish import build, record  # noqa: E402
from revise import verify  # noqa: E402


def coordinate(marks, axis, value):
    """Interpolate from exported tick positions, independently of the plotter."""
    ticks = sorted(
        (float(m.text.replace("−", "-")), m.center["xy".index(axis)])
        for m in marks
        if m.name.startswith(axis + ".")
    )
    (lo, a), (hi, b) = ticks[0], ticks[-1]
    return a + (value - lo) * (b - a) / (hi - lo)


class SettlingConditions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def run_data(self, load, zoom, entry, error_mv, *, unsettled=False, trigger=False):
        data = self.root / f"load-{load}.csv"
        with data.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["time_s", "vout_v", "iload_a"])
            for t in range(56):
                dt = t - 10
                # An early in-band sample is followed by a violation. Ignore
                # later disturbance beyond the declared 50 ns readout.
                error = 10 if dt < zoom or t > 50 else 3
                if dt == entry - 2 or entry <= dt <= 40:
                    error = error_mv
                if unsettled and t == 50:
                    error = 2
                writer.writerow(
                    [f"{t}e-9", 0.9 + error / 1000, load / 1000 if dt >= 0 else 0]
                )
        config = dict(
            csv=data.name,
            analysis="transient",
            source="synthetic",
            conditions=dict(load_ma=load),
            x="time_s",
            y="vout_v",
            units=dict(time_s="s", vout_v="V", iload_a="A"),
            start=10e-9,
            stop=50e-9,
            target=0.9,
            tolerance=0.001,
        )
        if trigger:
            config.update(trigger="iload_a", trigger_label="Load current")
        spec = data.with_suffix(".json")
        spec.write_text(json.dumps(config), encoding="utf-8")
        return record(spec)

    def export(self, runs, *, detail=False):
        out = self.root / "result"
        original = deepcopy(runs)
        keys = [f"{r.config['conditions']['load_ma']} mA" for r in runs]
        options = dict(keys=keys, factor="load_ma") if len(runs) == 2 else {}
        build(
            runs,
            out,
            width="single" if detail else "double",
            only=1 if detail else None,
            **options,
        )
        files = {p.name: p.read_bytes() for p in out.iterdir()}
        self.assertTrue(verify(out, runs))
        self.assertEqual(runs, original)
        self.assertEqual(files, {p.name: p.read_bytes() for p in out.iterdir()})
        state = json.loads(files["figure.json"])
        _, all_marks = read_page(out / "figure.pptx", state["settings"]["width_mm"])
        self.assertEqual(
            {m.groups for m in all_marks},
            {("panel.1",)} if detail else {("panel.0",), ("panel.1",)},
        )
        if not detail:
            full = [m for m in all_marks if m.groups == ("panel.0",)]
            self.assertEqual(
                next(m.text for m in full if m.name == "axis"), "Time (ns)"
            )
            self.assertFalse(any(m.name.startswith("Settled ") for m in full))
        self.marks = [m for m in all_marks if m.groups == ("panel.1",)]
        self.by_name = {m.name: m for m in self.marks}
        self.assertEqual(self.by_name["axis"].text, "Elapsed time (ns)")
        self.assertIn("Output error (mV)", self.by_name["quantity"].text)
        self.assertIn("Elapsed time starts at 10 ns", files["caption.txt"].decode())
        guides = [m for m in self.marks if m.name == "Guide"]
        self.vertical = [m for m in guides if m.a[0] == m.b[0]]
        limits = [m for m in guides if m.a[1] == m.b[1]]
        self.assertEqual(len(limits), 2)
        for line, value in zip(sorted(limits, key=lambda m: m.center[1]), (1, -1)):
            self.assertFalse(line.solid)
            self.assertEqual(line.ink, "#" + (GREY if len(runs) == 2 else RED))
            self.assertAlmostEqual(
                line.center[1], coordinate(self.marks, "y", value), places=3
            )
        return state["records"]

    def assert_entry(self, index, ns, mv, color):
        marker = self.by_name[f"Settled {index}"]
        self.assertEqual(marker.ink, "#" + color)
        self.assertEqual(marker.ink, self.by_name[f"trace.{index}"].ink)
        x, y = coordinate(self.marks, "x", ns), coordinate(self.marks, "y", mv)
        self.assertAlmostEqual(marker.center[0], x, places=3)
        self.assertAlmostEqual(marker.center[1], y, places=3)
        guide = min(self.vertical, key=lambda m: abs(m.center[0] - x))
        self.assertEqual(guide.ink, "#" + INK)
        self.assertAlmostEqual(guide.center[0], x, places=3)
        self.assertAlmostEqual(guide.box[1], y, places=3)
        self.assertAlmostEqual(guide.box[3], self.by_name["Frame"].box[3], places=3)

    def test_shared_zoom_and_last_entry_for_both_loads(self):
        runs = [self.run_data(2, 3, 11, 0.5), self.run_data(8, 8, 19, -0.5)]
        self.assertNotEqual(runs[0].panels[1].x[0], runs[1].panels[1].x[0])
        records = self.export(runs)
        self.assertEqual(len(self.vertical), 2)
        for i, row in enumerate(records):
            lo, hi = row["views"][1]["domain"]
            self.assertAlmostEqual(lo * 1e9, 3)
            self.assertAlmostEqual(hi * 1e9, 40)
            trace = self.by_name[f"trace.{i}"]
            self.assertAlmostEqual(
                trace.box[0], coordinate(self.marks, "x", 3), places=3
            )
            self.assertAlmostEqual(
                trace.box[2], coordinate(self.marks, "x", 40), places=3
            )
            self.assertEqual(trace.ink, self.by_name[f"Legend {i}"].ink)
            self.assertIn(f"Settling {(11, 19)[i]} ns", self.by_name[f"key.{i}"].text)
        self.assert_entry(0, 11, 0.5, RED)
        self.assert_entry(1, 19, -0.5, BLUE)

    def test_isolated_detail_has_no_false_marker_for_unsettled_run(self):
        runs = [
            self.run_data(2, 3, 11, 0.5, unsettled=True),
            self.run_data(8, 8, 19, -0.5),
        ]
        records = self.export(runs, detail=True)
        self.assertIsNone(records[0]["metrics"]["settling_s"])
        self.assertIn("Unsettled", self.by_name["key.0"].text)
        self.assertNotIn("Settled 0", self.by_name)
        self.assertEqual(len(self.vertical), 1)
        self.assert_entry(1, 19, -0.5, BLUE)

    def test_single_detail_reports_omitted_trigger(self):
        run = self.run_data(2, 3, 11, 0.5, trigger=True)
        (row,) = self.export([run], detail=True)
        self.assertIn("trigger", " ".join(row["withheld"]).lower())
        self.assertEqual(self.by_name["metric"].text, "Settling 11 ns")
        self.assertEqual(len(self.vertical), 1)
        self.assert_entry(0, 11, 0.5, BLUE)
