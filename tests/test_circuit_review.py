"""Challenge circuit revisions with changes visible and invisible on a paper figure."""

from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
from circuit_review import review  # noqa: E402
from netlist import read_netlist, draw  # noqa: E402

SOURCE = (ROOT / "research/circuits/sha.cir").read_text()
SUB = """* Bias filter
.subckt low in out g
R1 in mid 1k
R2 mid out 2k
C1 mid g 1p
.ends low
X1 d y 0 low
"""


class CircuitReviewTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a = Path(tmp.name) / "old.cir"
        self.b = Path(tmp.name) / "new.cir"

    @staticmethod
    def save(path, text, **kwargs):
        path.write_text(text, encoding="utf-8")
        return read_netlist(path, **kwargs)

    def test_parameter(self):
        old = self.save(self.a, SOURCE)
        new = self.save(self.b, SOURCE.replace("CLp outp 0 3p", "CLp outp 0 5p"))
        old["drawing"] = draw(old)[1]
        new["drawing"] = draw(new)[1]
        self.assertEqual(old["drawing"], new["drawing"])
        self.assertFalse(review(old, old)["needs_review"])
        result = review(old, new, results=["settling", "spectrum"])
        self.assertEqual(result["invalidated_results"], ["settling", "spectrum"])
        self.assertEqual(set(result["parameter_changes"]), {"CLP"})
        self.assertFalse(result["terminal_changes"])

    def test_permutation_and_hidden_model(self):
        text = SOURCE.splitlines(keepends=True)
        i = next(i for i, t in enumerate(text) if t.startswith("MS1 "))
        text[i], text[i + 1] = text[i + 1], text[i]
        old = self.save(self.a, SOURCE)
        new = self.save(self.b, "".join(text))
        self.assertTrue(review(old, new)["results_stale"])
        result = review(old, new, sources=(self.a, self.b))
        self.assertEqual(result["source"], "order_only")
        self.assertFalse(result["needs_review"])
        other = self.save(self.b, "".join(text).replace("kp=170u", "kp=171u"))
        result = review(old, other, sources=(self.a, self.b))
        self.assertTrue(result["results_stale"])
        self.assertEqual(result["source"], "changed")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            review(old, new, sources=(self.a, self.b))

    def test_detail_identity(self):
        full = self.save(self.a, SUB, expand=["X1"])
        detail = self.save(self.b, SUB, cell="low")
        result = review(full, detail, detail="X1")
        self.assertEqual(result["matched"], 3)
        self.assertFalse(result["needs_review"])
        split = self.save(
            self.b, SUB.replace("R1 in mid 1k", "R3 in extra 500\nR4 extra mid 500"), cell="low"
        )
        result = review(full, split, detail="X1")
        self.assertEqual(result["removed"], ["X1/R1"])
        self.assertEqual(result["added"], ["R3", "R4"])
        self.assertTrue(result["results_stale"])
        rename = self.save(self.b, SUB.replace("R1 in", "R5 in"), cell="low")
        result = review(full, rename, detail="X1", links={"instances": {"X1/R1": "R5"}})
        self.assertEqual(result["renamed"], {"X1/R1": "R5"})
        self.assertFalse(result["removed"])
        self.assertFalse(result["terminal_changes"])
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            review(full, detail, detail="X1", links={"instances": {"X1/R1": "R2"}})
        with self.assertRaisesRegex(ValueError, "expand"):
            review(full, detail, detail="X2")

    def test_label_and_drawing_only(self):
        old = self.save(self.a, SOURCE)
        old["drawing"] = draw(old)[1]
        new = deepcopy(old)
        new["drawing"]["view"]["labels"]["inp"] = "V_IN−"
        new["drawing"]["view"]["names"] = {"MP1": "M_OTHER"}
        result = review(old, new, results=["gain"])
        self.assertTrue(result["needs_review"])
        self.assertEqual(len(result["label_changes"]), 2)
        self.assertFalse(result["results_stale"])
        new["drawing"]["logical"]["@tg0.EN"] = "hold"
        result = review(old, new)
        self.assertTrue(result["results_stale"])
        self.assertIn("MS1.G", result["drawing_mismatches"]["after"])

    def test_gate_model_and_unknown(self):
        old = self.save(self.a, SOURCE)
        changed = self.save(self.b, SOURCE.replace("MS1 hp track", "MS1 hp hold"))
        result = review(old, changed)
        self.assertEqual(result["terminal_changes"], {"MS1.G": ["track", "hold"]})
        self.assertFalse(result["parameter_changes"])
        self.assertTrue(result["results_stale"])
        flipped = self.save(
            self.b, SOURCE.replace("MS1 hp track inp 0 nmod", "MS1 hp track inp 0 pmod")
        )
        self.assertIn("MS1", review(old, flipped)["model_changes"])
        opaque = self.save(self.b, SUB.replace("C1 mid g 1p", "X2 mid g foundry_private"))
        result = review(opaque, opaque)
        self.assertEqual(result["opaque"]["before"], ["low/X2"])
        self.assertTrue(result["results_stale"])
