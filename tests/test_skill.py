"""Regression checks for physical connectivity, editable slides and public examples."""

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ic-paper-figures"
sys.path.insert(0, str(SKILL / "scripts"))
from check_wiring import audit  # noqa: E402
from studio import ALL, generate  # noqa: E402
from inspect_pptx import inspect, issues, NS  # noqa: E402


def crossing():
    return {
        "expected": {"A": "x", "B": "x", "C": "y", "D": "y"},
        "pins": {"A": [0, 2], "B": [4, 2], "C": [2, 0], "D": [2, 4]},
        "wires": [[[0, 2], [4, 2]], [[2, 0], [2, 4]]],
    }


class WiringTests(unittest.TestCase):
    def test_crossing(self):
        self.assertEqual(audit(crossing()), [])

    def test_extra_dot_shorts_two_nets(self):
        self.assertIn("short", str(audit(dict(crossing(), dots=[[2, 2]]))))

    def test_missing_dot_on_t(self):
        s = crossing()
        del s["pins"]["D"]
        s["expected"] = dict.fromkeys(s["pins"], "a")
        s["wires"][1][1] = [2, 2]
        self.assertIn("missing junction", str(audit(s)))
        self.assertFalse(audit(dict(s, dots=[[2, 2]])))

    def test_gapped_wire(self):
        s = crossing()
        s["wires"][0] = [[0, 2], [1, 2]]
        s["wires"].append([[3, 2], [4, 2]])
        errors = str(audit(s))
        self.assertIn("open net x", errors)
        self.assertIn("dangling endpoint", errors)

    def test_pin_typo(self):
        s = crossing()
        del s["pins"]["B"]
        with self.assertRaises(ValueError):
            audit(s)

    def test_overlap(self):
        s = crossing()
        s["wires"].append([[0, 2], [1, 2]])
        self.assertIn("overlap", str(audit(s)))

    def test_diagonal(self):
        s = crossing()
        s["wires"][0][1] = [3, 3]
        with self.assertRaises(ValueError):
            audit(s)


class FigureTests(unittest.TestCase):
    def test_rebuild_and_compare(self):
        for name in ("pair", "sampler", "ota", "comparator", "ldo_nodes"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as folder:
                generate(Path(folder), [name])
                deck = Path(folder) / (name + ".pptx")
                public = ROOT / "examples" / deck.name
                spec = json.loads(deck.with_suffix(".json").read_text(encoding="utf-8"))
                expected = json.loads(public.with_suffix(".json").read_text(encoding="utf-8"))
                self.assertEqual(spec, expected)
                self.assertEqual(audit(spec), [])
                report = inspect(deck, 177.8)
                self.assertFalse(issues(report, True, True))
                self.assertGreater(report["slides"][0]["subscripts"], 0)
                self.assertIn(7.65, report["slides"][0]["explicit_run_pt"])
                with ZipFile(deck) as new, ZipFile(public) as old:
                    slide = "ppt/slides/slide1.xml"
                    self.assertEqual(
                        ET.canonicalize(new.read(slide)), ET.canonicalize(old.read(slide))
                    )
                    xml = ET.fromstring(new.read(slide))
                    ids = [e.get("id") for e in xml.findall(".//p:cNvPr", NS)]
                    self.assertEqual(len(ids), len(set(ids)))
                    # In these examples all group transforms are identity.
                    # Check the saved conductor endpoints, independent of their order.
                    segments = []
                    (conductors,) = [
                        q
                        for q in xml.findall(".//p:grpSp", NS)
                        if q.find("p:nvGrpSpPr/p:cNvPr", NS).get("name") == "Conductors"
                    ]
                    for obj in conductors.findall(".//p:cxnSp", NS):
                        if obj.find("p:nvCxnSpPr/p:cNvPr", NS).get("name") not in (
                            "Wire",
                            "Supply rail",
                        ):
                            continue
                        tr = obj.find("p:spPr/a:xfrm", NS)
                        off, ext = tr.find("a:off", NS), tr.find("a:ext", NS)
                        start = tuple(int(off.get(k)) / 25400 for k in "xy")
                        end = tuple(
                            start[i] + int(ext.get("c" + k)) / 25400 for i, k in enumerate("xy")
                        )
                        segments.append(sorted([start, end]))
                    expected = [
                        sorted([tuple(a), tuple(b)])
                        for wire in spec["wires"]
                        for a, b in zip(wire, wire[1:])
                    ]
                    self.assertCountEqual(segments, expected)

    def test_picture_and_notes(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Presentation()
            slide = p.slides.add_slide(p.slide_layouts[6])
            slide.shapes.add_picture(str(ROOT / "examples" / "pair.png"), 0, 0)
            slide.notes_slide.notes_text_frame.text = "private"
            fn = Path(folder) / "flat.pptx"
            p.save(fn)
            errors = str(issues(inspect(fn), True, True))
            self.assertIn("contains pictures", errors)
            self.assertIn("speaker notes", errors)
            self.assertIn("lacks groups", errors)


class ModelTests(unittest.TestCase):
    def test_every_sar_code(self):
        from converters import sar_trace

        for code in range(64):
            trace = sar_trace((code + 0.5) / 64)
            self.assertEqual(sum(keep << i for i, trial, keep, result in trace), code)
            self.assertEqual(trace[-1][-1], code)
        self.assertEqual([t[1] for t in sar_trace(0.7125)], [32, 48, 40, 44, 46, 45])

    def test_pole_splitting(self):
        from analog import transfer

        self.assertAlmostEqual(transfer(0, 0).real, 500)
        self.assertAlmostEqual(transfer(0, 2e-12).real, 500)
        self.assertGreater(abs(transfer(1e6, 0)), abs(transfer(1e6, 2e-12)))

    def test_single_elbow_and_rail(self):
        spec = json.loads((ROOT / "examples" / "ota.json").read_text(encoding="utf-8"))
        (branch,) = [w for w in spec["wires"] if spec["pins"]["M6.G"] in (w[0], w[-1])]
        self.assertEqual(len(branch), 3)
        self.assertIn(branch[0], spec["dots"])
        for key in ("pair", "ota"):
            spec = json.loads((ROOT / "examples" / (key + ".json")).read_text(encoding="utf-8"))
            ((a, b),) = spec["rails"]
            self.assertEqual(a[1], b[1])
            taps = [x for x, y in spec["dots"] if y == a[1]]
            self.assertEqual((min(taps) - a[0], b[0] - max(taps)), (5, 5))

    def test_loss_units_and_validation(self):
        from results import synthetic, organize, load_csv

        rows = list(synthetic())
        demo = organize(rows, 100)
        self.assertEqual(demo, organize(load_csv(ROOT / "examples" / "losses.csv"), 100))
        self.assertAlmostEqual(demo["Fixed A"][100][0], 100 * 120 / (120 + 9.66))
        for bad in (rows[1:], rows + [rows[0]], rows[:-1] + [(*rows[-1][:-1], float("nan"))]):
            with self.assertRaises(ValueError):
                organize(bad, 100)

    def test_public_gallery(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            generate(folder, ALL)
            for key in ALL:
                with self.subTest(key=key):
                    source = folder / (key + ".pptx")
                    public = ROOT / "examples" / source.name
                    with ZipFile(source) as a, ZipFile(public) as b:
                        slide = "ppt/slides/slide1.xml"
                        self.assertEqual(
                            ET.canonicalize(a.read(slide)), ET.canonicalize(b.read(slide))
                        )
                        self.assertFalse(any("notesSlides/" in n for n in b.namelist()))
                        slide_xml = ET.fromstring(b.read(slide))
                        fonts = {
                            e.get("typeface") for e in slide_xml.findall(".//a:rPr/a:latin", NS)
                        }
                        self.assertEqual(fonts, {"Arial"})
                        for r in slide_xml.findall(".//a:rPr", NS):
                            self.assertNotEqual(r.get("i"), "1")
                            self.assertEqual(r.get("b"), "1")
                    self.assertFalse(issues(inspect(public, 177.8), True, True))
                    self.assertTrue(public.with_suffix(".pdf").read_bytes().startswith(b"%PDF"))
                    self.assertTrue(public.with_suffix(".png").read_bytes().startswith(b"\x89PNG"))

    def test_gallery_languages(self):
        for file in [
            ROOT / "README.md",
            ROOT / "CONTRIBUTING.md",
            *(ROOT / "gallery").rglob("*.md"),
            *(ROOT / "docs").glob("*.md"),
            *SKILL.rglob("*.md"),
            *(ROOT / "evals").glob("*.*"),
        ]:
            text = file.read_text(encoding="utf-8").replace("\u7b80\u4f53\u4e2d\u6587", "")
            self.assertNotRegex(text, r"[\u3400-\u9fff]", str(file))
        from studio import CATEGORIES

        for section, keys in CATEGORIES.items():
            for folder in ("gallery", "docs/zh-CN/gallery"):
                page = (ROOT / folder / (section + ".md")).read_text(encoding="utf-8")
                self.assertEqual(
                    re.findall(r"!\[[^\n]+?\]\([./]*examples/(\w+)\.png", page), list(keys)
                )
            self.assertTrue((ROOT / "docs/media/collections" / (section + ".png")).is_file())

    def test_bundle(self):
        md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: " + SKILL.name, md.split("---")[1])
        self.assertEqual((SKILL / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
        for file in [
            SKILL / "SKILL.md",
            *SKILL.glob("references/*.md"),
            *ROOT.glob("README*.md"),
            ROOT / "CONTRIBUTING.md",
            *(ROOT / "docs").rglob("*.md"),
            *(ROOT / "gallery").rglob("*.md"),
            ROOT / "evals" / "README.md",
        ]:
            body = file.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", body):
                url = urlsplit(link)
                if url.scheme in {"http", "https"} or not url.path:
                    continue
                target = file.parent / unquote(url.path)
                self.assertTrue(target.exists(), f"{file.name}: {link}")


if __name__ == "__main__":
    unittest.main()
