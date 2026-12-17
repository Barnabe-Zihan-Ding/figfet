"""Route selection and regression cases on edited native slides."""
# ruff: noqa: E402

import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
from check_wiring import audit
from gate_leads import NS
from print_audit import audit as print_audit
from routing import mirror_path, place_label, place_pair, route_path
from verify_drawing import EXAMPLES, stock, verify


class RoutingTests(unittest.TestCase):
    def test_minimum_bends(self):
        self.assertEqual(route_path((0, 5), (80, 5)), [(0, 5), (80, 5)])
        self.assertEqual(route_path((0, 5), (80, 18)), [(0, 5), (80, 5), (80, 18)])
        self.assertEqual(
            route_path((0, 5), (80, 18), [(50, 2, 65, 8)]), [(0, 5), (0, 18), (80, 18)]
        )
        self.assertEqual(route_path((0, 0), (6, 0), via=[(3, 0)]), [(0, 0), (6, 0)])

    def test_approach_direction_and_boundary(self):
        self.assertEqual(
            route_path(
                (0, 2), (4, 2), [(1, 2, 1, 3)], via=[(3, 3)], clearance=1, bounds=(0, 0, 4, 4)
            ),
            [(0, 2), (0, 4), (3, 4), (3, 2), (4, 2)],
        )
        self.assertEqual(
            route_path((0, 0), (4, 0), via=[(8, 0)], bounds=(0, 0, 10, 10)),
            [(0, 0), (0, 10), (8, 10), (8, 0), (4, 0)],
        )

    def test_mirrored_pair(self):
        self.assertEqual(
            place_pair(50, 25, [14, 40, 66], size=(20, 18), boxes=[(66, 16, 70, 30)]),
            [(17, 25), (83, 25)],
        )
        with self.assertRaisesRegex(ValueError, "no clear"):
            place_pair(
                50,
                25,
                [8, 40, 84],
                size=(20, 18),
                boxes=[(66, 16, 70, 30)],
                bounds=(0, 0, 100, 50),
            )

    def test_foreign_wire_and_clearance(self):
        route = route_path((0, 4), (30, 4), occupied=[((9, 1), (9, 6))], bounds=(0, 0, 30, 15))
        self.assertEqual(route, [(0, 4), (0, 8), (30, 8), (30, 4)])
        self.assertEqual(mirror_path(route, 40), [(80, 4), (80, 8), (50, 8), (50, 4)])
        for kwargs in (
            {"boxes": [(2, -1, 6, 12)]},
            {"via": [(4, 10)]},
            {"occupied": [((2, 0), (6, 5))]},
            {"clearance": -1},
            {"via": [(0, 4)]},
        ):
            with self.assertRaises(ValueError):
                route_path((0, 4), (20, 4), bounds=(0, 0, 20, 8), **kwargs)

    def test_label_fallback(self):
        kwargs = dict(wires=[((0, 4), (40, 4))], boxes=[(0, 10, 12, 17)], bounds=(0, 0, 40, 20))
        self.assertEqual(
            place_label((10, 6), [(0, 14), (8, 14), (20, 8), (20, 14)], **kwargs), (20, 14)
        )
        with self.assertRaisesRegex(ValueError, "no clear"):
            place_label((10, 6), [(8, 14), (20, 8)], **kwargs)


def mutant(dest, key, change):
    master = ROOT / f"examples/{key}.pptx"
    spec = json.loads(master.with_suffix(".json").read_text())
    with ZipFile(master) as src, ZipFile(dest, "w") as out:
        for name in src.namelist():
            raw = src.read(name)
            if name == "ppt/slides/slide1.xml":
                page = ET.fromstring(raw)
                change(page)
                raw = ET.tostring(page)
            out.writestr(name, raw)
    return verify(dest, master, spec)


class ReadbackTests(unittest.TestCase):
    def test_all_native_mappings(self):
        for k in EXAMPLES:
            with self.subTest(example=k):
                p = ROOT / f"examples/{k}.pptx"
                report = stock(p, k)
                self.assertEqual(report["electrical"], [])
                self.assertEqual(report["review"], [])
                if k in ("mixer", "shifter", "bandgap"):
                    self.assertGreater(report["mirror_pairs"], 0)
                    self.assertEqual(audit(json.loads(p.with_suffix(".json").read_text())), [])

    @unittest.skipUnless(shutil.which("pdftotext"), "Poppler required")
    def test_new_proof_clearances(self):
        for k in ("mixer", "shifter", "bandgap"):
            p = ROOT / f"examples/{k}.pptx"
            self.assertEqual(print_audit(p, pdf=p.with_suffix(".pdf"))["warnings"], [])

    def test_polarity_swap_with_unchanged_spec(self):
        def swap(page):
            for shape in page.findall(".//p:sp", NS):
                runs = shape.findall(".//a:t", NS)
                text = "".join(r.text or "" for r in runs)
                if text in ("VIN+", "VIN−"):
                    runs[-1].text = runs[-1].text[:-1] + ("+" if text.endswith("−") else "−")

        with tempfile.TemporaryDirectory() as tmp:
            result = mutant(Path(tmp) / "swap.pptx", "comparator", swap)
            self.assertFalse(result["electrical"])
            self.assertEqual(len(result["review"]), 2)
            self.assertIn("'VIN+' changed to 'VIN−'", str(result["review"]))

    def test_physical_damage(self):
        def remove(page, label):
            for group in page.findall(".//p:grpSp", NS):
                for item in group:
                    meta = item.find("./*/p:cNvPr", NS)
                    if meta is not None and meta.get("name") == label:
                        group.remove(item)
                        return
            self.fail("no target")

        def move(page):
            group = next(
                g
                for g in page.findall(".//p:grpSp", NS)
                if g.find("./p:nvGrpSpPr/p:cNvPr", NS).get("name") == "M1"
            )
            x = group.find("./p:grpSpPr/a:xfrm/a:off", NS)
            x.set("x", str(int(x.get("x")) + 25400))

        def short(page):
            dot = next(
                i
                for i in page.findall(".//p:sp", NS)
                if i.find("./p:nvSpPr/p:cNvPr", NS).get("name") == "Junction"
            )
            tr = dot.find("./p:spPr/a:xfrm", NS)
            for name, c in zip("xy", (156, 78)):
                half = int(tr.find("a:ext", NS).get("c" + name)) // 2
                tr.find("a:off", NS).set(name, str(c * 25400 - half))

        for fn, msg in (
            (lambda p: remove(p, "Junction"), "missing junction"),
            (lambda p: remove(p, "Conductor"), "missing wire"),
            (move, "broken mirror"),
            (short, "short"),
        ):
            with self.subTest(msg=msg), tempfile.TemporaryDirectory() as tmp:
                result = mutant(Path(tmp) / "bad.pptx", "mixer", fn)
                self.assertIn(msg, str(result["electrical"]))
                self.assertTrue(result["review"])

    def test_group_effect_and_redirect(self):
        def invisible(page):
            ET.SubElement(page.find(".//p:grpSp/p:grpSpPr", NS), "{" + NS["a"] + "}effectDag")

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "bad.pptx"
            with self.assertRaisesRegex(ValueError, "group effect"):
                mutant(dest, "pair", invisible)
            ref = ROOT / "examples/pair.pptx"
            with ZipFile(ref) as src, ZipFile(dest, "w") as out:
                for n in src.namelist():
                    raw = src.read(n)
                    if n == "ppt/_rels/presentation.xml.rels":
                        raw = raw.replace(b"slides/slide1.xml", b"slides/slide2.xml")
                    out.writestr(n, raw)
                out.writestr("ppt/slides/slide2.xml", src.read("ppt/slides/slide1.xml"))
            with self.assertRaisesRegex(ValueError, "unreferenced"):
                verify(dest, ref, json.loads(ref.with_suffix(".json").read_text()))

    def test_ambiguous_transform_is_rejected(self):
        def flip(page):
            page.find(".//p:grpSp/p:grpSpPr/a:xfrm", NS).set("flipH", "1")

        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError, "flipped"):
            mutant(Path(tmp) / "flip.pptx", "shifter", flip)
