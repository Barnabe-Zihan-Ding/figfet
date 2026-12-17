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
from symbols import (  # noqa: E402
    canvas,
    cap,
    dot,
    fet,
    grid_cap,
    group,
    label,
    line,
    power_cap,
    source,
)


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

    def test_all_terminal_coordinates_stay_exact_at_fractional_scales(self):
        for scale in (1.15, 1.5):
            with self.subTest(scale=scale):
                out = self.folder / str(scale)
                report = focus(self.mixer, out, "M1", scale)
                leads = {m["id"] for m in report["retained_leads"]}
                marks = read_page(out / "detail.pptx")[1]
                ends = {p for m in marks if m.id in leads for p in (m.a, m.b)}
                pins = [
                    m.b if m.name == "Gate lead" else m.a
                    for m in marks
                    if m.name == "Gate lead"
                    or (m.name in ("Source", "Drain") and m.a[0] == m.b[0])
                ]
                self.assertEqual(len(pins), 3)
                self.assertTrue(all(pin in ends for pin in pins))

    def test_common_source_path_needs_wiring_context(self):
        master = ROOT / "examples/pair.pptx"
        with self.assertRaisesRegex(ValueError, "--context"):
            focus(master, self.out, "M1", 1.5, context=["M2"])
        self.assertFalse(self.out.exists())
        report = focus(master, self.out, "M1", 1.5, context=["M2", "Conductors"])
        # The unrelated supply network and the ground stub below the absent tail
        # source are in the same group as the pair's shared source connection.
        self.assertEqual(len(report["omitted_context_wires_and_dots"]), 6)
        marks = read_page(self.out / "detail.pptx")[1]
        sources = [m.a for m in marks if m.name == "Source" and m.a[0] == m.b[0]]
        wires = [m for m in marks if m.name == "Wire"]
        self.assertFalse(any(m.name == "Supply rail" for m in marks))
        self.assertEqual(sum(m.name == "Junction" for m in marks), 3)
        self.assertEqual(len(wires), 10)
        elbows = {
            m.b if m.a in sources else m.a
            for m in wires
            if m.a in sources or m.b in sources
        }
        self.assertEqual(len(elbows), 2)
        self.assertTrue(any({m.a, m.b} == elbows for m in wires))

    def test_only_marked_crossings_connect_selected_pins(self):
        deck, shapes = canvas(100, 120)
        devices = group(shapes, "Pair")
        upper = fet(devices, 70, 25)
        lower = fet(devices, 35, 70)
        label(devices, 85, 25, "M1")
        label(devices, 50, 70, "M2")
        wires = group(shapes, "Wiring")
        line(wires, upper["G"], (10, 25))
        line(wires, lower["D"], (35, 10))
        line(wires, lower["G"], (10, 70))
        src = self.folder / "crossing.pptx"
        deck.save(src)
        focus(src, self.folder / "plain", "Pair", 1.5, width_mm=120 * 25.4 / 72)
        dot(wires, 35, 25)
        deck.save(src)
        with self.assertRaisesRegex(ValueError, "--context"):
            focus(src, self.out, "Pair", 1.5, width_mm=120 * 25.4 / 72)
        self.assertFalse(self.out.exists())

    def test_intact_tee_still_needs_its_junction(self):
        deck, shapes = canvas(100, 120)
        devices = group(shapes, "Bank")
        left = fet(devices, 20, 25, side=1)
        right = fet(devices, 90, 25)
        lower = fet(devices, 55, 41)
        label(devices, 70, 41, "M3")
        wires = group(shapes, "Wiring")
        line(wires, left["G"], right["G"])
        line(wires, lower["D"], (55, 25))
        line(wires, lower["G"], (10, 41))
        dot(wires, 55, 25)
        src = self.folder / "tee.pptx"
        deck.save(src)
        with self.assertRaisesRegex(ValueError, "--context"):
            focus(src, self.out, "Bank", 1.5, width_mm=120 * 25.4 / 72)
        focus(src, self.out, "Bank", 1.5, context=["Wiring"], width_mm=120 * 25.4 / 72)
        marks = read_page(self.out / "detail.pptx")[1]
        self.assertEqual(sum(m.name == "Junction" for m in marks), 1)

    def test_library_source_and_capacitor_outer_anchors(self):
        for name, symbol, offset, options in [
            ("plate", cap, 2.6, {}),
            ("grid", grid_cap, 3, {}),
            ("power", power_cap, 2.6, {}),
            ("current", source, 10, {}),
            ("voltage", source, 10, {"voltage": True}),
            ("controlled", source, 10, {"controlled": True}),
        ]:
            with self.subTest(symbol=name):
                deck, shapes = canvas(100, 120)
                device = group(shapes, "Device")
                symbol(device, 60, 50, **options)
                label(device, 85, 50, name)
                line(shapes, (60, 50 - offset), (60, 15))
                line(shapes, (60, 85), (60, 50 + offset))
                src = self.folder / (name + ".pptx")
                deck.save(src)
                result = focus(
                    src, self.folder / name, "Device", 1.5, width_mm=120 * 25.4 / 72
                )
                leads = result["retained_leads"]
                self.assertEqual(len(leads), 2)
                self.assertEqual(leads[0]["a"], (60, 50 - offset))
                self.assertEqual(leads[1]["b"], (60, 50 + offset))
                for lead in leads:
                    self.assertAlmostEqual(math.dist(lead["a"], lead["b"]), 8)

    def test_full_bridge_group_needs_no_extra_context(self):
        master = ROOT / "research/figures/current_mode.pptx"
        report = focus(master, self.out, "Bootstrap and synchronous bridge 1", 1.5)
        self.assertTrue(report["omitted_marks"])
        self.assertTrue((self.out / "detail.pptx").exists())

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
