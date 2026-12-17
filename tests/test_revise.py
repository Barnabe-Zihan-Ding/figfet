"""Fresh measurements, preserved edits and visible conflicts."""

from pathlib import Path
import json
from pptx import Presentation
from pptx.dml.color import RGBColor
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "research/transfer"
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
from revise import baseline, refresh, verify, native  # noqa: E402
from publish import build, record  # noqa: E402
from plan import plan  # noqa: E402
from evidence import analyze  # noqa: E402


from paper_values import resolve  # noqa: E402


class Revision(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.work.cleanup)
        cls.root = Path(cls.work.name)
        cls.a = record(FIX / "nominal.json")
        cls.b = record(FIX / "loaded.json")
        cls.base = cls.root / "base"
        build([cls.a], cls.base, width="transactions")

    def test_values_in_more_than_one_location(self):
        spec = self.root / "bindings.json"
        text = self.root / "source.txt"
        spec.write_text(
            json.dumps(
                {
                    "template": "source.txt",
                    "figures": {
                        "ota": {"folder": "base", "inputs": [str(FIX / "nominal.json")]}
                    },
                }
            )
        )
        text.write_text(
            "Unity at [[ota.A.unity_hz|MHz|2]] MHz. Table & [[ota.A.unity_hz|MHz|2]]"
        )
        draft, links = resolve(spec)
        self.assertEqual(draft.count("19.22"), 2)
        self.assertEqual(len(links["uses"]), 2)
        text.write_text("[[ota.A.unity_hz|mV|1]]")
        with self.assertRaisesRegex(ValueError, "unit mismatch"):
            resolve(spec)

    def test_choose_control(self):
        result = plan(
            [FIX / f"{key}.json" for key in ("nominal", "loaded", "reversed")], "load_f"
        )
        self.assertEqual([x["inputs"] for x in result["matched"]], [[1, 2]])
        self.assertEqual(len(result["separate"]), 2)
        self.assertFalse(result["unreadable"])
        info = plan([FIX / "nominal.csv", FIX / "missing.csv"])
        self.assertEqual(len(info["unreadable"]), 1)
        self.assertEqual(info["inputs"][0]["questions"][0]["fields"]["analysis"], "ac")

    def edit(self, key, fn):
        p = self.root / "edit.pptx"
        deck = Presentation(str(self.base / "figure.pptx"))
        fn(next(q for q in deck.slides[0].shapes[0].shapes if q.name == key))
        deck.save(p)
        return p

    def test_three_generations(self):
        def move(q):
            q.left -= 4 * 25400
            q.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(
                "000000"
            )

        edited = self.edit("metric", move)
        folder = self.root / "second"
        state = refresh(self.base, edited, [self.b], folder)
        self.assertTrue(verify(folder, [self.b]))
        self.assertEqual(state["revision"]["placements"][0]["dx"], -4 * 25400)
        self.assertIn("4.835 MHz", (folder / "caption.txt").read_text())
        self.assertNotIn("19.22 MHz", (folder / "caption.txt").read_text())
        third = self.root / "third"
        refresh(folder, folder / "figure.pptx", [self.a], third)
        self.assertTrue(verify(third, [self.a]))

        def summary(path):
            return native(Presentation(str(path)))["panel.0"]["metric"]

        self.assertEqual(summary(edited).left, summary(third / "figure.pptx").left)
        self.assertEqual(summary(edited).text, summary(third / "figure.pptx").text)
        self.assertEqual(
            summary(edited).text_frame.paragraphs[0].runs[0].font.color.rgb,
            summary(third / "figure.pptx")
            .text_frame.paragraphs[0]
            .runs[0]
            .font.color.rgb,
        )

    def test_conflicts_leave_no_output(self):
        for name, fn in [
            ("metric", lambda q: setattr(q, "text", "Unity at 1 Hz")),
            ("quantity", lambda q: setattr(q, "left", q.left + 20 * 25400)),
            ("trace.0", lambda q: setattr(q, "top", q.top + 25400)),
        ]:
            output = self.root / "blocked"
            with self.assertRaises(ValueError):
                refresh(self.base, self.edit(name, fn), [self.b], output)
            self.assertFalse(output.exists())
        self.assertTrue(verify(self.base, [self.a]))

    def test_changed_files_and_provenance(self):
        with self.assertRaises(ValueError):
            verify(self.base, [self.b])
        changed = analyze(
            FIX / "nominal.csv", dict(self.a.config, source="measurement")
        )
        with self.assertRaisesRegex(ValueError, "unchanged data"):
            refresh(self.base, self.base / "figure.pptx", [changed], self.root / "fake")
        p = self.root / "changed"
        build([self.a], p)
        (p / "caption.txt").write_text("incorrect")
        with self.assertRaisesRegex(ValueError, "caption"):
            baseline(p)

    def test_matched_condition_name(self):
        folder = self.root / "two"
        build([self.a, self.b], folder, factor="load_f", keys=["2 pF", "8 pF"])
        with self.assertRaisesRegex(ValueError, "legend condition"):
            refresh(
                folder, folder / "figure.pptx", [self.b, self.a], self.root / "swapped"
            )
        self.assertTrue(verify(folder, [self.a, self.b]))
