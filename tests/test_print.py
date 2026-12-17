# ruff: noqa: E402
"""Frozen skill-owned masters, placed geometry, and independent proof diagnostics."""

import hashlib
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

from PIL import Image
from pptx import Presentation
from pptx.util import Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
import print_audit as pa
from compare_proofs import compare, difference
from studio import generate
from panels import isolate


def leaves(shapes):
    for obj in shapes:
        if hasattr(obj, "shapes"):
            yield from leaves(obj.shapes)
        else:
            yield obj


class PrintChecks(unittest.TestCase):
    def test_every_deck(self):
        for p in sorted((ROOT / "examples").glob("*.pptx")):
            with self.subTest(p=p):
                result = pa.audit(p)
                self.assertEqual(result["errors"], [])
                self.assertEqual(result["size_pt"][0], 504)

    def test_approved_masters(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            generate(folder, ["symbols", "notation"])
            self.assertEqual(len(set(pa.PROFILE["plates"]["symbols"]["groups"]) - {"(page)"}), 24)
            for key, row in pa.PROFILE["plates"].items():
                for ext in ("pdf", "pptx"):
                    data = (ROOT / f"examples/{key}.{ext}").read_bytes()
                    self.assertEqual(hashlib.sha256(data).hexdigest(), row[ext + "_sha256"])
                self.assertEqual(pa.audit(folder / (key + ".pptx"), plate=key)["errors"], [])

    def test_negative_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fault.pptx"
            deck = Presentation(ROOT / "examples/symbols.pptx")
            items = list(leaves(deck.slides[0].shapes))
            next(i for i in items if i.name == "Gate").left += Pt(2)
            next(
                i for i in items if i.name == "Supply rail" and not i.has_text_frame
            ).line.width = Pt(1.5)
            next(i for i in items if i.has_text_frame and i.text).text_frame.paragraphs[0].runs[
                0
            ].font.size = Pt(8)
            deck.save(path)
            errors = " ".join(pa.audit(path, plate="symbols")["errors"])
            for phrase in (
                "plate differs: NMOS",
                "channel gap",
                "expected solid 1.45",
                "type below",
            ):
                self.assertIn(phrase, errors)
            self.assertTrue(pa.audit(ROOT / "examples/ota.pptx", 88.9)["errors"])

    def test_isolated_device_scale(self):
        with tempfile.TemporaryDirectory() as tmp:
            for col in ("single", "double"):
                deck = Presentation(ROOT / "examples/mixer.pptx")
                path = Path(tmp) / (col + ".pptx")
                isolate(deck, "mixer", "a", col).save(path)
                self.assertEqual(pa.audit(path, panel=True)["errors"], [])
                gate = next(m for m in leaves(deck.slides[0].shapes) if m.name == "Gate")
                gate.left += Pt(1)
                deck.save(path)
                self.assertIn("channel gap", str(pa.audit(path, panel=True)["errors"]))

    def test_ink_and_color(self):
        a = Image.new("RGB", (16, 16), "white")
        a.putpixel((2, 6), (0, 0, 0))
        b = a.copy()
        b.putpixel((2, 6), (0, 0, 255))
        _, r = difference(a, b)
        self.assertEqual((r["changed_px"], r["ink_iou"]), (1, 1))
        b.putpixel((2, 6), (255, 255, 255))
        b.putpixel((3, 6), (0, 0, 0))
        _, r = difference(a, b)
        self.assertEqual(
            (r["changed_px"], r["ink_iou"], r["changed_box_px"]), (2, 0, (2, 6, 4, 7))
        )

    @unittest.skipUnless(shutil.which("pdftocairo"), "install Poppler for proof tests")
    def test_proof(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = ROOT / "examples/symbols.pdf"
            out = Path(tmp) / "diff.png"
            self.assertFalse(compare(ref, ref, out, 72, plate="symbols")["changed_px"])
            with self.assertRaisesRegex(ValueError, "size"):
                compare(ref, ROOT / "examples/notation.pdf", out)
            with self.assertRaisesRegex(ValueError, "fingerprint"):
                compare(ref, ref, out, plate="notation")
            self.assertFalse(pa.audit(ref.with_suffix(".pptx"), pdf=ref)["warnings"])
