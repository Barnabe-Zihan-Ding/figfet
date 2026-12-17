"""Guard the standalone implementation, model and plots shown in the README."""

from dataclasses import replace
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
from current_mode import build  # noqa: E402
from native_page import read_page  # noqa: E402
from print_audit import audit, check_geometry  # noqa: E402


class PaperFigures(unittest.TestCase):
    def test_two_channels_and_returns(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "current_mode.pptx"
            build().save(path)
            size, marks = read_page(path)
            self.assertEqual(size, (504, 275))
            self.assertFalse(audit(path)["errors"])
            _, master = read_page(ROOT / "research/figures/current_mode.pptx")
            self.assertEqual(
                [m.signature for m in marks], [m.signature for m in master]
            )

        nets = [m for m in marks if m.name in ("Wire", "Signal")]
        # Keep the two DCR returns distinct, including their connection to the
        # physical capacitor plates and the non-inverting PWM inputs.
        wires = {(m.a, m.b, m.ink) for m in nets}
        self.assertEqual(len(nets), len(wires))
        for y in (88, 215):
            for x, port in ((332, y - 57), (354, y - 75)):
                self.assertIn(((x, y - 30), (x, port), "#0000FF"), wires)
                self.assertIn(((x, port), (316, port), "#0000FF"), wires)
            self.assertIn(((282, y - 66), (43, y - 66), "#0000FF"), wires)
            self.assertIn(((43, y - 66), (43, y - 25), "#0000FF"), wires)
            self.assertIn(((50, y - 18), (64, y - 18), "#000000"), wires)
            self.assertIn(((7, y), (64, y), "#000000"), wires)
        self.assertIn(((400, 268), (7, 268), "#000000"), wires)
        self.assertEqual(sum(m.name == "Gate" for m in marks), 4)
        self.assertEqual(sum(m.name == "Inductor" for m in marks), 2)

    def test_bad_device_edits(self):
        # Perturb the actual placed marks independently of the build script.
        size, marks = read_page(ROOT / "research/figures/current_mode.pptx")
        amps = [m for m in marks if m.name == "Amplifier" and not m.text]
        self.assertEqual(len(amps), 5)
        amp = next(m for m in amps if "DCR" in m.groups[-1])
        source = next(
            m for m in marks if m.name == "Current source" and m.kind == "ellipse"
        )
        shaft = next(m for m in marks if m.name == "Current" and m.kind == "line")
        plate = next(m for m in marks if m.name == "Power plate")
        bar = next(m for m in marks if m.name == "Cathode")
        positive = next(m for m in marks if m.text == "+" and m.groups == amp.groups)
        for obj, error, changes in [
            (
                amp,
                "34 x 36",
                dict(name="Differential sense amplifier", b=(amp.b[0], amp.a[1] + 16)),
            ),
            (
                amp,
                "centered triangular",
                dict(vertices=((1, 0), (0, 0.25), (1, 1), (1, 0))),
            ),
            (positive, "polarity", dict(b=(positive.b[0], positive.b[1] + 2))),
            (source, "13.5 x 13.5", dict(b=(source.a[0] + 12, source.a[1] + 12))),
            (source, "1.35 pt", dict(stroke=0.82)),
            (shaft, "0.75 pt", dict(stroke=1.05)),
            (shaft, "downward current", dict(a=shaft.b, b=shaft.a)),
            (
                plate,
                "parallel plate",
                dict(a=(plate.a[0], plate.a[1] + 1), b=(plate.b[0], plate.b[1] + 1)),
            ),
            (bar, "cathode", dict(stroke=1.5)),
        ]:
            with self.subTest(obj=obj.id, error=error):
                changed = [
                    replace(m, **changes) if m.id == obj.id else m for m in marks
                ]
                self.assertIn(error, str(check_geometry(size, changed)[0]))

    def test_return_stays_off_the_ground_bar(self):
        size, marks = read_page(ROOT / "research/figures/current_mode.pptx")
        wires = [(m.a, m.b) for m in marks if m.kind == "line"]
        dots = {m.center for m in marks if m.name == "Junction"}
        for x, y, end in [(443, 125, 133), (253, 125, 131), (253, 252, 258)]:
            self.assertIn((x, y), dots)
            self.assertIn(((x, y), (x, end)), wires)
        branch = next(m for m in marks if m.a == (404, 125) and m.b == (443, 125))
        touching = replace(branch, a=(404, 133), b=(443, 133))
        self.assertIn("vertical stem", str(check_geometry(size, [*marks, touching])[0]))

    def test_paper_roles_and_numbering(self):
        for key in (
            "folded_circuit",
            "folded_model",
            "folded_results",
            "sha_circuit",
            "sha_results",
            "current_mode",
        ):
            with self.subTest(key=key):
                path = ROOT / "research/figures" / key
                for ext in (".pptx", ".pdf", ".png"):
                    self.assertTrue(path.with_suffix(ext).is_file())
                size, marks = read_page(path.with_suffix(".pptx"))
                self.assertLessEqual(size[0], 504)
                labels = {m.text for m in marks}
                self.assertEqual(
                    {"(a)", "(b)", "(c)", "(d)"} & labels,
                    {"(a)", "(b)", "(c)"} if key.endswith("_results") else set(),
                )
                self.assertEqual(
                    any(m.name == "Gate" for m in marks),
                    key.endswith("_circuit") or key == "current_mode",
                )
                self.assertEqual("−Gmvid" in labels, key == "folded_model")
