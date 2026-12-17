"""Regressions for polarity, waveform selection, review sheets and language."""

import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/ic-paper-figures/scripts"))
from adc_options import adc_options  # noqa: E402
from artwork_text import require_english  # noqa: E402
from charge import turn_off  # noqa: E402
from check_wiring import audit  # noqa: E402
from inspect_pptx import inspect, issues  # noqa: E402
from ldo_nodes import transient, ldo_spec, ldo_nodes, ldo_options  # noqa: E402
from node_wave import project  # noqa: E402
from options import comparison, save_options  # noqa: E402
from render import proof_copy  # noqa: E402
from symbols import canvas, finish_deck, label  # noqa: E402


def props(deck):
    return deck.slides[0]._element.xpath(".//p:cNvPr")


class WaveformTests(unittest.TestCase):
    def test_edges_and_limits(self):
        pts, xy = project([(0, 0), (1, 0), (1, 1), (2, 1)], 5, 10, 80, 20)
        self.assertEqual(pts, [(5, 30), (45, 30), (45, 10), (85, 10)])
        with self.assertRaises(ValueError):
            xy(3, 0)
        for seq in [[(1, 0), (0, 1)], [(0, 0), (1, 0)], [(0, 0), (1, float("nan"))]]:
            with self.assertRaises(ValueError):
                project(seq, 0, 0, 3, 4)
        flat, _ = project([(0, 1), (1, 1)], 0, 0, 2, 2, limits=(0, 2))
        self.assertEqual(flat, [(0, 1), (2, 1)])

    def test_gate_sign_and_source_motion(self):
        for device, gate_sign in [("pmos", -1), ("nmos", 1)]:
            for compact in (True, False):
                spec = ldo_spec(device, compact)
                self.assertFalse(audit(spec))
                self.assertEqual(spec["expected"]["EA.+" if device == "pmos" else "EA.-"], "fb")
                self.assertEqual(spec["expected"]["MP.S" if device == "pmos" else "MN.D"], "in")
            for event, sign in [("apply", 1), ("release", -1)]:
                waves = transient(event, device)
                self.assertEqual([y for x, y in waves["iload"] if x == 0], [0, sign])
                self.assertLess(sign * dict(waves["vout"])[1], 0)
                self.assertGreater(gate_sign * sign * waves["vg"][-1][1], 0.98)
                for (_, vo), (_, fb), (_, vg), (_, ip) in zip(
                    *(waves[k] for k in ["vout", "vfb", "vg", "ip"])
                ):
                    self.assertAlmostEqual(fb, vo / 2)
                    self.assertAlmostEqual(vg - vo if device == "nmos" else -vg, ip)
        waves = transient()
        self.assertEqual([y for x, y in waves["iload"] if x == 8], [1, 0])
        self.assertGreater(dict(waves["vout"])[9], 0)

    def test_charge_conservation(self):
        a, b, total = turn_off(-20e-15, 0.5, 1e-12, 12e-15, -0.7)
        self.assertLess(a, 0)
        self.assertLess(b, 0)
        self.assertAlmostEqual(total * 1012, -10 - 12 * 0.7)
        with self.assertRaises(ValueError):
            turn_off(1, 0.5, 1, 1, -1)

    def test_exact_trace_subset(self):
        deck = ldo_nodes(nodes=[], flow=False)
        self.assertFalse(any(e.get("name", "").startswith("Trace / ") for e in props(deck)))
        with self.assertRaises(ValueError):
            ldo_options(nodes=[])
        variants, maps = ldo_options(event="apply", single=True, nodes=["vg", "iload", "vout"])
        for (_, deck), spec in zip(variants, maps):
            self.assertFalse(audit(spec))
            self.assertEqual(deck.slide_width, 252 * 25400)
            titles = [p.get("name", "") for p in props(deck)]
            self.assertCountEqual(
                [s for s in titles if s.startswith("Trace / ")],
                ["Trace / vg", "Trace / iload", "Trace / vout"],
            )


class ReviewTests(unittest.TestCase):
    def test_english_artwork(self):
        require_english("Reset · Integrate · ΔV ± 5 µV · Φ × Ω − 10 °C")
        deck, g = canvas(40)
        for bad in ["Reset \u590d\u4f4d", "\u7a4d\u5206", "V\uff0cI", "\U00020001"]:
            with self.assertRaisesRegex(ValueError, "English"):
                label(g, 20, 10, bad)
        item = label(g, 20, 10, "Reset")
        item.text = "\u590d\u4f4d"
        with self.assertRaisesRegex(ValueError, "English"):
            finish_deck(deck)
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "custom.pptx"
            deck.save(src)
            self.assertIn("English", str(issues(inspect(src))))
            with self.assertRaisesRegex(ValueError, "English"):
                proof_copy(src, Path(tmp) / "copy.pptx", 1)

    def test_native_sheets_and_manifest(self):
        for items, maps, key in [
            (*ldo_options(), "ldo_nodes"),
            (adc_options(), None, "performance"),
        ]:
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp) / "choices"
                rows = save_options(folder, key, items, maps=maps)
                self.assertEqual([q["option"] for q in rows], list("ABC"))
                manifest = (folder / "options.json").read_text(encoding="utf-8")
                self.assertEqual(json.loads(manifest), rows)
                for row in rows:
                    path = folder / row["file"]
                    self.assertFalse(issues(inspect(path), True, True))
                    if maps:
                        spec = path.with_suffix(".json").read_text(encoding="utf-8")
                        self.assertFalse(audit(json.loads(spec)))
                self.assertFalse(issues(inspect(folder / "compare.pptx"), True, True))
                board = comparison(items)
                ids = [q.get("id") for q in props(board)]
                self.assertEqual(len(ids), len(set(ids)))
                with self.assertRaisesRegex(ValueError, "fresh"):
                    save_options(folder, key, items)

    def test_unfit_inputs(self):
        left, _ = canvas(55)
        right, _ = canvas(55, 252)
        with self.assertRaisesRegex(ValueError, "width"):
            comparison([("Full", left), ("Small", right)])
        with self.assertRaisesRegex(ValueError, "English"):
            comparison([("\u5c40\u90e8", left), ("B", left)])
        left.slides[0].notes_slide.notes_text_frame.text = "private"
        with self.assertRaisesRegex(ValueError, "notes"):
            comparison([("A", left), ("B", left)])

    def test_all_review_files(self):
        for f in (ROOT / "gallery").rglob("*.pptx"):
            with self.subTest(file=f.name):
                self.assertFalse(issues(inspect(f), True, True))
