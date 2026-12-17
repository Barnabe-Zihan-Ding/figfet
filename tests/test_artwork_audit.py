"""Exercise the standalone circuit profile on published and deliberately altered figures."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from pptx.util import Pt
from pptx.oxml.xmlchemy import OxmlElement

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/figfet/scripts"
sys.path.insert(0, str(SCRIPTS))

from artwork_audit import audit  # noqa: E402
from colors import BLUE, GRID, ORANGE, RED  # noqa: E402
from symbols import block, canvas, circle, dot, fet, group, label, line, rgb, route, sub  # noqa: E402


class StandaloneStyle(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "test.pptx"
        self.prs, self.layer = canvas(120, 252)
        nested = group(self.layer, "Signal path")
        self.wire = line(nested, (20, 60), (90, 60))
        block(nested, 90, 42, 72, 36, "Gain stage")
        self.pin = circle(nested, 20, 60)
        self.port = label(nested, 20, 48, sub("V", "IN"))
        line(nested, (162, 60), (232, 60), BLUE)
        label(nested, 232, 48, sub("V", "O"), BLUE)
        label(nested, 126, 10, sub("V", "DD"))

    def check(self, *allow):
        self.prs.save(self.path)
        return audit(self.path, width_mm=88.9, allow=allow)

    def test_published_circuits(self):
        for name in ("sha", "ldo"):
            doc = ROOT / "research/figures" / (name + ".pptx")
            with self.subTest(name=name):
                result = audit(doc, width_mm=177.8)
                self.assertGreater(result["labels"], 20)
                self.assertEqual(result["errors"], [])
        self.assertEqual(self.check()["errors"], [])

    def test_changed_nested_run_wire_and_fill(self):
        # Keep both shape names and the first text run unchanged.
        second = self.port.text_frame.paragraphs[0].runs[1]
        second.font.color.rgb = rgb("1F497D")
        self.wire.line.color.rgb = rgb("445566")
        self.pin.fill.fore_color.rgb = rgb("E1ECF5")
        errors = self.check("annotation")["errors"]
        self.assertEqual(len(errors), 3)
        for role, color in [
            ("text", "#1F497D"),
            ("stroke", "#445566"),
            ("fill", "#E1ECF5"),
        ]:
            self.assertIn(f"{role}: off-palette {color}", "\n".join(errors))

    def test_tint_and_retyped_label(self):
        node = self.wire._element.xpath("p:spPr/a:ln/a:solidFill/a:srgbClr")[0]
        tint = OxmlElement("a:tint")
        tint.set("val", "55000")
        node.append(tint)
        self.port.text = "Input"
        result = self.check()
        self.assertIn("opaque RGB", str(result["errors"]))
        self.assertIn("every run", str(result["errors"]))

    def test_structure_and_requested_explanations(self):
        label(self.layer, 57, 12, "First stage")
        line(self.layer, (20, 88), (230, 88), GRID, 0.5)
        label(self.layer, 60, 101, "Bias increases", ORANGE)
        label(self.layer, 185, 101, "Bias decreases", RED)
        issues = self.check()["errors"]
        self.assertEqual(len(issues), 4)
        self.assertEqual(sum("footer:" in issue for issue in issues), 2)
        self.assertIn("separator:", str(issues))
        self.assertIn("header:", str(issues))
        report = self.check("header", "footer", "separator")
        self.assertEqual(report["errors"], [])
        self.assertEqual(len(report["exceptions"]), 4)

    def test_annotations_do_not_excuse_wrong_type(self):
        title = label(self.layer, 75, 11, "Stage II")
        title.text_frame.paragraphs[0].runs[0].font.size = Pt(24)
        self.port.text_frame.paragraphs[0].runs[0].font.size = Pt(11)
        self.pin.fill.fore_color.rgb = rgb("E8E8FF")
        self.assertIn("off-palette", str(self.check()["errors"]))
        result = self.check("header", "annotation")
        self.assertEqual(len(result["errors"]), 3)
        self.assertIn("type below print floor", str(result["errors"]))
        self.assertIn("undersized", str(result["errors"]))
        self.assertIn("oversized", str(result["errors"]))
        with self.assertRaisesRegex(ValueError, "override"):
            self.check("everything")

    def test_a_gate_with_only_a_label_fails(self):
        fet(self.layer, 60, 90)
        label(self.layer, 34, 90, sub("V", "B"))
        self.assertIn("missing MOS gate wire", str(self.check()["errors"]))

    def test_elbows_and_true_junctions(self):
        route(self.layer, [(40, 80), (70, 80), (70, 102)])
        dot(self.layer, 70, 80)
        self.assertIn("plain elbow", str(self.check("return")["errors"]))
        line(self.layer, (70, 80), (86, 80))
        self.assertFalse(self.check()["errors"])

    def test_gate_return_and_intentional_obstruction(self):
        fet(self.layer, 38, 80, side=1)
        route(self.layer, [(53, 80), (64, 80), (64, 111), (162, 111), (162, 82)])
        self.assertIn("review long return", str(self.check()["errors"]))
        report = self.check("return")
        self.assertFalse(report["errors"])
        self.assertEqual(len(report["exceptions"]), 1)
        block(self.layer, 95, 72, 52, 20, "Buffer")
        self.assertFalse(self.check()["errors"])

    def test_distant_feedback_rows_are_not_local_returns(self):
        fet(self.layer, 200, 78)
        route(self.layer, [(185, 78), (171, 78), (171, 110), (90, 110), (90, 85)])
        self.assertFalse(self.check()["errors"])

    def test_path_ink_and_matching_type(self):
        self.prs.save(self.path)
        self.assertFalse(audit(self.path, 88.9, paths="signal")["errors"])
        report = audit(self.path, 88.9, paths="opposed")
        self.assertIn("missing path in #EE0000", str(report["errors"]))
        label(self.layer, 68, 49, sub("V", "A"), RED)
        self.prs.save(self.path)
        self.assertEqual(len(audit(self.path, 88.9, paths="opposed")["errors"]), 1)
        self.wire.line.color.rgb = rgb(RED)
        self.prs.save(self.path)
        self.assertFalse(audit(self.path, 88.9, paths="opposed")["errors"])

    def test_export_rejects_decorated_copy_before_replacing_proofs(self):
        self.wire.line.color.rgb = rgb("235C85")
        label(self.layer, 62, 12, "Input stage")
        label(self.layer, 100, 109, "Load increases", "AF3442")
        line(self.layer, (10, 93), (242, 93), GRID, 0.5)
        self.prs.save(self.path)
        old = self.path.with_suffix(".pdf")
        old.write_bytes(b"preserve")
        result = subprocess.run(
            [
                sys.executable,
                SCRIPTS / "render.py",
                "--circuit",
                "--width-mm",
                "88.9",
                "--paths",
                "opposed",
                self.path,
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        for issue in ("#235C85", "#AF3442", "separator:", "header:", "footer:"):
            self.assertIn(issue, result.stderr)
        self.assertEqual(old.read_bytes(), b"preserve")
        self.assertFalse(self.path.with_suffix(".png").exists())

    def test_collisions_and_cli_exit(self):
        label(self.layer, 50, 60, "P")
        label(self.layer, 50, 60, "Q")
        self.prs.save(self.path)
        proc = subprocess.run(
            [
                sys.executable,
                SCRIPTS / "artwork_audit.py",
                self.path,
                "--width-mm",
                "88.9",
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 1, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertIn("intersects stroke", str(report["errors"]))
        self.assertIn("overlaps label", str(report["errors"]))
