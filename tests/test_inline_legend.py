"""Exercise native plot keys at paper scale, including dense signals."""

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "research/transfer"
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))

from evidence import Panel, Record  # noqa: E402
from native_page import read_page  # noqa: E402
from paper_plot import WIDTHS, _free_slot, chart, summary  # noqa: E402
from publish import record  # noqa: E402
from revise import apply  # noqa: E402


class InlineLegend(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.deck = Path(tmp.name) / "figure.pptx"

    def render(self, records, width, keys=None):
        chart(records, width, keys).save(self.deck)
        self.mm = WIDTHS[width] * 25.4 / 72
        _, marks = read_page(self.deck, self.mm)
        return [
            {m.name: m for m in marks if m.groups == (f"panel.{index}",)}
            for index in range(len(records[0].panels))
        ]

    def assert_inside(self, area, obj):
        left, top, right, bottom = area.box
        x, y, u, v = obj.box
        self.assertTrue(left < x <= u < right and top < y <= v < bottom, obj.name)

    def test_matched_sweeps(self):
        runs = [record(FIX / f"{name}.json") for name in ("nominal", "loaded")]
        keys = ["2 pF", "8 pF"]
        for width in WIDTHS:
            for panel, marks in enumerate(self.render(runs, width, keys)):
                area = marks["Legend area"]
                self.assert_inside(marks["Frame"], area)
                for i, r in enumerate(runs):
                    line, key, trace = [
                        marks[s + str(i)] for s in ("Legend ", "key.", "trace.")
                    ]
                    self.assert_inside(area, line)
                    self.assert_inside(area, key)
                    self.assertAlmostEqual(line.center[1], key.center[1], places=3)
                    self.assertLess(line.box[2], key.box[0])
                    self.assertEqual((line.ink, line.solid), (trace.ink, trace.solid))
                    self.assertIn(keys[i], key.text)
                    self.assertIn(summary(r.panels[panel], r.metrics), key.text)
                    self.assertGreater(trace.id, area.id)

    def test_single_metric_and_edited_labels(self):
        r = record(FIX / "nominal.json")
        for i, marks in enumerate(self.render([r], "single")):
            self.assertNotIn("Legend 0", marks)
            self.assert_inside(marks["Frame"], marks["metric"])
            self.assertEqual(marks["metric"].text, summary(r.panels[i], r.metrics))
        with self.assertRaisesRegex(ValueError, "legend area"):
            apply(
                self.deck,
                [
                    dict(
                        panel="panel.0", label="metric", dx=10 * 25400, dy=0, color=None
                    )
                ],
                self.mm,
            )

    def test_sparse_segments_and_guides(self):
        # Neither endpoint lies in a proposed key, but the segment crosses it.
        frame = (0, 0, 100, 100)
        self.assertIsNone(_free_slot(frame, 80, 60, [((0, 0), (100, 100))]))
        self.assertIsNone(_free_slot(frame, 80, 60, [((50, 0), (50, 100))]))
        self.assertIsNone(_free_slot(frame, 80, 60, [((100, 50), (0, 50))]))

    def test_dense_data_gain_headroom_instead_of_occlusion(self):
        runs = []
        for offset in (0, 1):
            x = list(range(101))
            y = [(n + offset) % 2 for n in x]
            signal = Panel(x, y, "Time", "Output", "s", "V")
            runs.append(Record({}, {}, [signal], [], "", len(x)))
        for width in ("single", "double"):
            (marks,) = self.render(runs, width, ["Clock A", "Clock B"])
            area = marks["Legend area"]
            self.assert_inside(marks["Frame"], area)
            for i in range(2):
                self.assertLess(area.box[3], marks[f"trace.{i}"].box[1])
                self.assertIn("1 V p–p", marks[f"key.{i}"].text)
                self.assertEqual(len(runs[i].panels[0].x), 101)
