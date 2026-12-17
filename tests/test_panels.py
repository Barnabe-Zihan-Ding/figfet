"""Check the editable panel export at the actual publication widths."""

import json
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/ic-paper-figures/scripts"))
from chopper import chopper  # noqa: E402
from converters import pipeline  # noqa: E402
from panels import export_panels, isolate  # noqa: E402
from results import losses, synthetic  # noqa: E402


def leaves(shapes):
    for shape in shapes:
        if hasattr(shape, "shapes"):
            yield from leaves(shape.shapes)
        else:
            yield shape


def labels(deck):
    return [s.text for s in leaves(deck.slides[0].shapes) if s.has_text_frame and s.text]


class PanelTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name) / "chopper.pptx"
        self.out = Path(temp.name) / "export"
        chopper().save(self.source)

    def test_selection_widths_and_shared_annotation(self):
        original = self.source.read_bytes()
        report = export_panels(self.source, self.out, "chopper", " (B), a, b", "both")
        self.assertEqual(
            [(r["panel"], r["width_mm"]) for r in report],
            [("b", 88.9), ("b", 177.8), ("a", 88.9), ("a", 177.8)],
        )
        self.assertEqual(json.loads(next(self.out.glob("*.json")).read_text()), report)
        self.assertEqual(self.source.read_bytes(), original)
        for row in report:
            with self.subTest(file=row["file"]):
                deck = Presentation(self.out / row["file"])
                self.assertEqual(len(deck.slides), 1)
                self.assertEqual(deck.slide_width.pt, 252 if row["columns"] == "single" else 504)
                text = labels(deck)
                # Both views need the shared input and gain. The unused phase must disappear.
                self.assertTrue(any("A = 20" in t and "1.2 mV" in t for t in text))
                self.assertFalse(any(t.startswith(("(a)", "(b)")) for t in text))
                self.assertIn("Signal routing in Φ" + ("1" if row["panel"] == "a" else "2"), text)
                self.assertEqual(text.count("Straight"), 2 if row["panel"] == "a" else 0)
                self.assertEqual(text.count("Crossed"), 2 if row["panel"] == "b" else 0)
                self.assertFalse(row["needs_reflow"])

    def test_listing_and_all_with_letters(self):
        stream = StringIO()
        with redirect_stdout(stream):
            self.assertEqual(export_panels(self.source, self.out, "chopper", "list", "single"), [])
        self.assertFalse(self.out.exists())
        self.assertEqual([s.split()[0] for s in stream.getvalue().splitlines()], list("abcd"))
        report = export_panels(self.source, self.out, "chopper", "all", "single", keep_letter=True)
        self.assertEqual([r["panel"] for r in report], list("abcd"))
        for row in report:
            text = labels(Presentation(self.out / row["file"]))
            self.assertTrue(any(t.startswith(f"({row['panel']})") for t in text))

    def test_conflict_or_invalid_choice_publishes_no_partial_set(self):
        with self.assertRaises(ValueError):
            export_panels(self.source, self.out, "chopper", "a,x", "single")
        self.out.mkdir(exist_ok=True)
        previous = self.out / "chopper_b_double.pptx"
        previous.write_bytes(b"existing draft")
        with self.assertRaises(ValueError):
            export_panels(self.source, self.out, "chopper", "a,b", "both")
        self.assertEqual(list(self.out.iterdir()), [previous])
        self.assertEqual(previous.read_bytes(), b"existing draft")

    def test_only_stock_single_column_uses_a_compact_redraw(self):
        deck = pipeline()
        heading = next(
            s for s in leaves(deck.slides[0].shapes) if getattr(s, "text", "").startswith("(a)")
        )
        heading.text_frame.paragraphs[0].runs[0].text = "(a)  Edited pipeline"
        deck.save(self.source)
        custom = export_panels(self.source, self.out, "pipeline", "a", "single")
        self.assertIn("Edited pipeline", labels(Presentation(self.out / custom[0]["file"])))
        pipeline().save(self.source)
        stock = self.out / "stock"
        rows = export_panels(self.source, stock, "pipeline", "a", "both", stock=True)
        by_width = {r["columns"]: labels(Presentation(stock / r["file"])) for r in rows}
        self.assertIn("Align subcodes 1–4", by_width["single"])
        self.assertNotIn("Align subcodes 1–4", by_width["double"])
        for text in by_width.values():
            self.assertIn("D[9:0]", text)
            self.assertFalse(any(t.startswith("(a)") for t in text))

    def test_loss_chart_overlays_and_table(self):
        losses(list(synthetic())).save(self.source)
        for letter in "abcd":
            with self.subTest(panel=letter):
                deck = Presentation(self.source)
                isolate(deck, "losses", letter)
                shapes = deck.slides[0].shapes
                names = [s.name for s in leaves(shapes)]
                text = labels(deck)
                # Copied axes, guides and load ticks must not duplicate shape IDs.
                ids = shapes._spTree.xpath(".//p:cNvPr/@id")
                self.assertEqual(len(set(ids)), len(ids))
                if letter in "ab":
                    self.assertEqual(names.count("Axes"), 1)
                    self.assertEqual(names.count("Guide"), 1)
                    self.assertEqual(names.count("Efficiency"), 3 if letter == "a" else 0)
                    self.assertEqual(names.count("Efficiency gain"), int(letter == "b"))
                    self.assertEqual(text.count("Load current (mA)"), 1)
                    for tick in ("10", "20", "40", "100", "200", "500"):
                        self.assertIn(tick, text)
                    self.assertNotIn("Table top", names)
                else:
                    self.assertIn("Loss (mW)", text)
                    self.assertEqual(names.count("Table top"), 1)
                    self.assertEqual(names.count("Common zero"), int(letter == "c"))
                    self.assertNotIn("Axes", names)
