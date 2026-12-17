"""Check that local emphasis is a reversible, tightly scoped drawing edit."""

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from pptx import Presentation
from pptx.util import Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
from emphasize_mos import emphasize  # noqa: E402
from native_page import read_page  # noqa: E402
from panels import _leaves  # noqa: E402
from print_audit import check_geometry  # noqa: E402
from symbols import canvas, circle, dot, fet, group, label, line, sub  # noqa: E402


class EmphasizeMosTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "result"
        self.mixer = ROOT / "examples/mixer.pptx"

    def test_full_slide_unchanged_except_device_and_lead_ends(self):
        original = self.mixer.read_bytes()
        report = emphasize(self.mixer, self.out, "M1", 1.15, width_mm=177.8)
        self.assertEqual(original, self.mixer.read_bytes())
        size, before = read_page(self.mixer)
        page, after = read_page(self.out / "emphasis.pptx")
        self.assertEqual(size, page)
        self.assertEqual([m.id for m in before], [m.id for m in after])
        self.assertEqual(set(report["terminals"]), {"G", "D", "S"})
        wires = {row["id"]: row for row in report["terminals"].values()}
        self.assertEqual(len(wires), 3)
        for old, new in zip(before, after):
            self.assertEqual((old.stroke, old.runs), (new.stroke, new.runs))
            if new.id in wires:
                row = wires[new.id]
                self.assertIn(row["far"], (old.a, old.b))
                self.assertEqual({new.a, new.b}, {row["far"], row["pin"]})
                self.assertLess(new.length, old.length)
            elif "M1" in old.groups and not old.text:
                for p, q in zip((old.a, old.b), (new.a, new.b)):
                    for x, y, origin in zip(p, q, report["center"]):
                        self.assertAlmostEqual(y - origin, (x - origin) * 1.15, places=3)
            else:
                self.assertEqual(old, new)
        # A requested emphasis is an exception on this slide, never a new symbol standard.
        self.assertTrue(check_geometry(page, after)[0])
        with self.assertRaisesRegex(ValueError, "new output"):
            emphasize(self.mixer, self.out, "M2", 1.15)

    def fixture(self, *, bulk=False, duplicate=False, short=False, pmos=False):
        deck, shapes = canvas(90, 120)
        device = group(shapes, "M8")
        pins = fet(device, 60, 43, pmos=pmos, bulk=bulk)
        label(device, 34.5, 54, sub("M", "8"))
        for pin, (x, y) in pins.items():
            if pin == "G":
                line(shapes, (38 if short else 18, y), (x, y))
            else:
                line(shapes, (x, y), (x, 16 if y < 43 else 70))
        if duplicate:
            line(shapes, pins["G"], (20, 43))
        source = self.root / "example.pptx"
        deck.save(source)
        return source

    def test_pmos_named_source_and_label_clearance(self):
        source = self.fixture(pmos=True)
        report = emphasize(source, self.out, "M8", 1.35, width_mm=120 * 25.4 / 72)
        self.assertLess(report["terminals"]["S"]["pin"][1], 43)
        old, new = [
            next(m for m in read_page(p)[1] if m.text) for p in (source, self.out / "emphasis.pptx")
        ]
        self.assertNotEqual(old.center, new.center)
        self.assertEqual(old.runs, new.runs)

    def test_reject_ambiguous_or_crowded_edits(self):
        for options in [dict(bulk=True), dict(duplicate=True), dict(short=True)]:
            with self.subTest(options=options), self.assertRaises(ValueError):
                emphasize(self.fixture(**options), self.out, "M8", 1.3, width_mm=120 * 25.4 / 72)
            self.assertFalse(self.out.exists())
        for group_name, scale in [
            ("M1", 1),
            ("M1", 1.36),
            ("M1", float("nan")),
            ("M1", 1.35),
            ("unknown", 1.15),
        ]:
            with self.subTest(group=group_name, scale=scale), self.assertRaises(ValueError):
                emphasize(self.mixer, self.out, group_name, scale)
            self.assertFalse(self.out.exists())

    def test_gate_clearance_stops_at_tap_or_port_but_not_bare_crossing(self):
        for feature in ("junction", "tee", "port", "crossing"):
            with self.subTest(feature=feature):
                deck, shapes = canvas(100, 120)
                device = group(shapes, "M1")
                pins = fet(device, 60, 50)
                label(device, 75, 50, sub("M", "1"))
                line(shapes, pins["D"], (60, 10))
                line(shapes, pins["S"], (60, 90))
                line(shapes, pins["G"], (10, 50))
                # The pin at x=45 moves to 41.25. A tap at 38 loses 3.75 pt of clearance.
                if feature == "port":
                    circle(shapes, 38, 50)
                else:
                    line(shapes, (38, 25), (38, 50 if feature == "tee" else 75))
                    if feature == "junction":
                        dot(shapes, 38, 50)
                src = self.root / (feature + ".pptx")
                out = self.root / feature
                deck.save(src)
                if feature == "crossing":
                    result = emphasize(src, out, "M1", 1.25, width_mm=120 * 25.4 / 72)
                    self.assertEqual(result["terminals"]["G"]["far"], (10, 50))
                else:
                    with self.assertRaisesRegex(ValueError, "G: insufficient lead clearance"):
                        emphasize(src, out, "M1", 1.25, width_mm=120 * 25.4 / 72)
                    self.assertFalse(out.exists())

    def test_refuse_bad_master_and_discard_failed_proof(self):
        deck = Presentation(self.mixer)
        gate = next(m for m in _leaves(deck.slides[0].shapes) if m.name == "Gate")
        gate.left += Pt(2)
        source = self.root / "bad.pptx"
        deck.save(source)
        with self.assertRaisesRegex(ValueError, "original"):
            emphasize(source, self.out, "M2", 1.15)
        with (
            patch("render.render"),
            patch("emphasize_mos.proof_warnings", return_value=["collision"]),
        ):
            with self.assertRaisesRegex(ValueError, "collision"):
                emphasize(self.mixer, self.out, "M1", 1.15, render=True)
        self.assertFalse(self.out.exists())
