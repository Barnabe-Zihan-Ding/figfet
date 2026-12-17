"""Structural import, terminal-level checks and native readback on actual SPICE decks."""

from copy import deepcopy
import json
from pathlib import Path
from random import Random
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))

from netlist import parse, read_netlist, draw  # noqa: E402
from verify_drawing import extract, verify  # noqa: E402
from native_page import read_page  # noqa: E402
from print_audit import check_geometry  # noqa: E402

PAIR = """* Single-ended differential pair with active load
M1 left ip tail 0 nf
M2 out im tail 0 nf
M3 left left vdd vdd pf
M4 out left vdd vdd pf
M5 tail bias 0 0 nf
.model pf pmos
.model nf nmos
"""
CELLS = """* Two separate instances of a hierarchical load
.subckt loads v i
R1 v mid 1k
C1 mid i 1p
.ends loads
.subckt bank a g
Xl a g loads
.ends
X1 in1 0 bank
X2 in2 0 bank
"""
DECK = ROOT / "research/circuits"


class StructuralTest(unittest.TestCase):
    def test_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "result"
            result = parse(
                f"R1 a b 10k\n.control\nshell touch {target}\n.endc\n.include missing.lib"
            )
            self.assertFalse(target.exists())
            self.assertEqual(set(result["instances"]), {"R1"})
            self.assertEqual(result["unresolved_directives"][0]["reason"], ".include")
            with self.assertRaisesRegex(ValueError, "unknown directives"):
                draw(result)

    def test_hierarchical(self):
        top = parse(CELLS)
        self.assertEqual(top["boundaries"]["X1"]["pins"], {"a": "in1", "g": "0"})
        flat = parse(CELLS, expand=["X1", "x2", "X1/XL", "x2/xl"])
        self.assertEqual(flat["instances"]["X1/XL/R1"]["pins"], {"A": "in1", "B": "X1/XL/mid"})
        self.assertEqual(flat["instances"]["X2/XL/C1"]["pins"], {"A": "X2/XL/mid", "B": "0"})
        self.assertEqual(top["cells"], flat["cells"])
        self.assertEqual(parse(CELLS, cell="loads")["instances"]["R1"]["line"], 3)
        with self.assertRaisesRegex(ValueError, "count mismatch"):
            parse(CELLS.replace("X1 in1 0", "X1 in1"))
        with self.assertRaisesRegex(ValueError, "expand known"):
            parse(CELLS, expand=["X1/XL"])

    def test_spectre(self):
        deck = parse(
            """simulator lang=spectre
global 0
subckt cell (P N)
M1 (P P N N) nmos w=10u
ends cell
X1 (VDD 0) cell
X2 (vdd 0) cell
I3 (a b c d) foundryCell
""",
            "spectre",
            expand=["X1", "X2"],
        )
        self.assertEqual(deck["instances"]["X1/M1"]["pins"]["G"], "VDD")
        self.assertEqual(deck["instances"]["X2/M1"]["pins"]["G"], "vdd")
        self.assertEqual(deck["opaque"], ["I3"])
        self.assertEqual(deck["instances"]["I3"]["pins"], dict(zip("1234", "abcd")))
        self.assertFalse(deck["unresolved_directives"])

    def test_unknown_wrappers(self):
        graph = parse("X10 y out gnd 0 unknown_core\n+ w=1u\nM10 a b c 0 unknown")
        self.assertEqual(graph["opaque"], ["M10", "X10"])
        self.assertNotIn("G", graph["instances"]["X10"]["pins"])
        self.assertEqual(graph["instances"]["M10"]["pins"]["G"], "b")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            parse("R1 a b 10k\nr1 c d 1")
        with self.assertRaisesRegex(ValueError, "recursive"):
            parse(".subckt r a b\nX0 a b r\n.ends\nX1 a b r", expand=["X1", "X1/X0"])

    def test_pair_is_by_topology(self):
        deck, pin_map = draw(parse(PAIR))
        self.assertEqual(pin_map["logical"]["M1.G"], "ip")
        self.assertEqual(pin_map["logical"]["M2.G"], "im")
        self.assertEqual(pin_map["body_ties"]["M3"], "vdd")
        shuffled = "\n".join(reversed(PAIR.splitlines())).replace("M3 ", "M77 ")
        _, changed = draw(parse(shuffled))
        self.assertEqual(changed["pins"]["M77.G"], pin_map["pins"]["M3.G"])
        for fic in ("M4 out im", "M4 out ip"):
            altered = parse(PAIR.replace("M4 out left", fic))
            with self.assertRaisesRegex(ValueError, "no automatic"):
                draw(altered)
            with self.assertRaisesRegex(ValueError, "short|open"):
                draw(altered, pin_map["view"])

    def test_cell_boundary(self):
        graph = parse(CELLS, cell="bank")
        view = dict(
            size=[252, 100],
            devices={"XL": [68, 25, 116, 50, ["v"], ["i"]]},
            ports=[["a", 40, 50, 0, -10], ["g", 212, 50, 0, -10]],
            routes=[[[40, 50], "XL:v"], ["XL:i", [212, 50]]],
        )
        _, pin_map = draw(graph, view)
        self.assertNotEqual(pin_map["logical"]["XL:v"], pin_map["logical"]["XL:i"])
        with self.assertRaisesRegex(ValueError, "every formal"):
            draw(graph, dict(view, devices={"XL": [68, 25, 116, 50, ["v"], []]}))

    def test_manual(self):
        graph = parse("R1 in out 1k\nC1 out 0 1p")
        view = dict(
            size=[252, 100],
            devices={"R1": [90, 25, "h"], "C1": [160, 57, "v"]},
            ports=[["in", 40, 25, 0, -10], ["out", 212, 25, 0, -10]],
            grounds=[[160, 80]],
            labels={"in": "V_IN", "out": "V_O"},
            routes=[
                [[40, 25], "R1.A"],
                ["R1.B", [212, 25]],
                [[160, 25], "C1.A"],
                ["C1.B", [160, 80]],
            ],
        )
        _, pin_map = draw(graph, view)
        self.assertEqual(pin_map["dots"], [(160, 25)])
        with self.assertRaisesRegex(ValueError, "ambiguous label"):
            draw(graph, dict(view, labels={"in": "V_O", "out": "V_O"}))
        with self.assertRaisesRegex(ValueError, "only test"):
            draw(graph, dict(view, devices={"R1": [90, 25, "h"]}, omit=["C1"]))

    def test_opposing_input_paths(self):
        from artwork_audit import audit

        graph = parse(PAIR)
        _, original = draw(graph)
        view = dict(original["view"], highlight=["im"], contrast=["ip"])
        deck, revised = draw(graph, view)
        for key in ("expected", "logical", "pins", "wires", "dots"):
            self.assertEqual(revised[key], original[key])
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "pair.pptx"
            deck.save(path)
            self.assertEqual(audit(path, 88.9, paths="opposed")["errors"], [])
        for bad in (["im"], ["vdd"], ["0"], ["missing"], "ip"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                draw(graph, dict(view, contrast=bad))

    def test_visible_edits(self):
        from pptx import Presentation

        with tempfile.TemporaryDirectory() as tmp:
            master, edit = Path(tmp) / "ref.pptx", Path(tmp) / "edit.pptx"
            prs, spec = draw(parse(PAIR))
            prs.save(master)
            prs = Presentation(master)
            wire = prs.slides[0].shapes[0].shapes[0]
            wire.left += 12700
            prs.save(edit)
            self.assertTrue(verify(edit, master, spec)["electrical"])
            prs = Presentation(master)
            label = next(s for s in prs.slides[0].shapes if s.name == "VIN+")
            label.text = "VIN−"
            prs.save(edit)
            self.assertTrue(verify(edit, master, spec)["review"])

    def test_declaration_permutations(self):
        """Ordering may change source lines. It must preserve the complete chosen view."""
        from netlist_layout import automatic

        rng = Random(23)
        for key in ("sha", "ring", "ota", "ldo"):
            rows = (DECK / (key + ".cir")).read_text().splitlines()
            parts = [row for row in rows if row and row[0] not in ".*"]
            models = [row for row in rows if row.startswith(".model")]
            reference = automatic(parse("\n".join(rows))["instances"])
            for _ in range(64):
                rng.shuffle(parts)
                graph = parse("\n".join(parts + models))
                self.assertEqual(automatic(graph["instances"]), reference)

    def test_simulated_circuits(self):
        for key in ("ota", "ldo", "ring", "sha"):
            with self.subTest(circuit=key), tempfile.TemporaryDirectory() as tmp:
                path = DECK / (key + ".cir")
                graph = read_netlist(path)
                prs, mapping = draw(graph)
                outfile = Path(tmp) / "native.pptx"
                prs.save(outfile)
                size, marks = read_page(outfile)
                self.assertEqual(check_geometry(size, marks), ([], []))
                self.assertEqual(extract(marks, mapping)[1], [])
                # Compare against the raw physical order, independently of the importer.
                for line in path.read_text().splitlines():
                    if line.startswith("M"):
                        dev, d, g, s, b, *_ = line.lower().split()
                        for term, node in zip("DGS", (d, g, s)):
                            terminal = dev.upper() + "." + term
                            for macro, bindings in mapping["transmission_gates"].items():
                                for pin in ("A", "B", "EN", "EN_BAR"):
                                    targets = bindings[pin]
                                    if terminal == targets or (
                                        isinstance(targets, list) and terminal in targets
                                    ):
                                        terminal = macro + "." + pin
                            self.assertEqual(mapping["logical"][terminal], node)
                        self.assertEqual(mapping["body_ties"][dev.upper()], b)
                remap = json.loads(json.dumps(mapping["view"]))
                self.assertEqual(draw(graph, remap)[1]["logical"], mapping["logical"])
                if key == "sha":
                    self.assertEqual(len(mapping["transmission_gates"]), 2)
                    self.assertEqual(mapping["logical"]["@tg0.EN_BAR"], "hold")
                    self.assertEqual(mapping["logical"]["@tg1.EN"], "track")
                    wrong = deepcopy(graph)
                    wrong["instances"]["MS2"]["pins"]["G"] = "track"
                    with self.assertRaisesRegex(ValueError, "parallel"):
                        draw(wrong, remap)
                if key == "ota":
                    wrong = deepcopy(remap)
                    wrong["devices"]["M1"], wrong["devices"]["M2"] = (
                        wrong["devices"]["M2"],
                        wrong["devices"]["M1"],
                    )
                    with self.assertRaises(ValueError):
                        draw(graph, wrong)
