"""Zoom requests operate on a copy, preserve native leads and never stretch devices."""

import math
from pathlib import Path
import sys
import tempfile
import unittest

from pptx import Presentation
from pptx.util import Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
from focus_device import focus, groups  # noqa: E402
from native_page import read_page  # noqa: E402
from panels import _leaves  # noqa: E402


class RequestedDetails(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.folder = Path(work.name)
        self.out = self.folder / "detail"
        self.mixer = ROOT / "examples/mixer.pptx"

    def test_single_mos_includes_original_terminal_leads(self):
        initial = self.mixer.read_bytes()
        report = focus(self.mixer, self.out, "M1", 1.5)
        marks = read_page(self.out / "detail.pptx")[1]
        self.assertEqual(initial, self.mixer.read_bytes())
        self.assertEqual(report["source_width_pt"], 504)
        self.assertEqual(len(report["retained_leads"]), 3)
        self.assertEqual([m.text for m in marks if m.text], ["M1"])
        channel = next(m for m in marks if m.name == "Channel")
        self.assertAlmostEqual(channel.length, 20.4 * 1.5, places=3)
        self.assertAlmostEqual(channel.stroke, 1.35 * 1.5, places=3)
        gate = next(m for m in marks if m.name == "Gate lead")
        self.assertTrue(
            any(m.name == "Conductor" and gate.b in (m.a, m.b) for m in marks)
        )
        with self.assertRaisesRegex(ValueError, "new detail folder"):
            focus(self.mixer, self.out, "M2", 1.5)

    def test_select_context_at_native_width(self):
        master = ROOT / "research/figures/current_mode.pptx"
        selection = [
            "Common output and load",
            "Outer voltage loop and Type II compensation",
        ]
        report = focus(master, self.out, selection[0], 1.3, context=[selection[1]])
        self.assertEqual(report["source_width_pt"], 504)
        _, marks = read_page(self.out / "detail.pptx")
        self.assertEqual({m.groups[0] for m in marks}, set(selection))
        self.assertTrue(report["omitted_marks"])
        self.assertTrue((self.out / "detail.json").is_file())

    def test_no_silent_selection_or_scale(self):
        for scale in [0, 1, -2, math.nan, math.inf]:
            with self.assertRaisesRegex(ValueError, "enlargement"):
                focus(self.mixer, self.out, "M1", scale)
        with self.assertRaisesRegex(ValueError, "unique group"):
            focus(self.mixer, self.out, "missing", 1.5)
        deck = Presentation(self.mixer)
        choices = {p[-1]: g for g, p in groups(deck.slides[0].shapes)}
        choices["M2"].name = "M1"
        temp = self.folder / "ambiguous.pptx"
        deck.save(temp)
        with self.assertRaisesRegex(ValueError, "unique group"):
            focus(temp, self.out, "M1", 1.5)
        report = focus(temp, self.out, f"#{choices['M1'].shape_id}", 2)
        self.assertEqual(report["groups"][0]["id"], choices["M1"].shape_id)

    def test_cannot_bypass_master_check(self):
        deck = Presentation(self.mixer)
        gate = next(m for m in _leaves(deck.slides[0].shapes) if m.name == "Gate")
        gate.left += Pt(2)
        bad = self.folder / "invalid.pptx"
        deck.save(bad)
        with self.assertRaisesRegex(ValueError, "original"):
            focus(bad, self.out, "M2", 1.25)
        self.assertFalse(self.out.exists())
