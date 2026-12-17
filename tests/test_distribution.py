"""Verify the identity, installation and first run of the distributed skill."""

from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class DistributionTests(unittest.TestCase):
    def test_install_examples(self):
        self.assertEqual(
            list((ROOT / "skills").glob("*/SKILL.md")), [ROOT / "skills/figfet/SKILL.md"]
        )
        for file in ("README.md", "README.zh-CN.md", "docs/setup.md", "docs/zh-CN/setup.md"):
            with self.subTest(file=file):
                guide = (ROOT / file).read_text(encoding="utf-8")
                self.assertEqual(
                    re.findall(r"^npx skills add (\S+) --skill (\S+)$", guide, re.M),
                    [("Barnabe-Zihan-Ding/figfet", "figfet")],
                )
                self.assertIn("$figfet", guide)

    def test_clean_install(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            archive = work / "figfet-skill.zip"
            subprocess.run(
                [sys.executable, ROOT / "tools/package_skill.py", archive],
                cwd=work,
                check=True,
                capture_output=True,
            )
            with ZipFile(archive) as bundle:
                self.assertIsNone(bundle.testzip())
                self.assertEqual({path.split("/")[0] for path in bundle.namelist()}, {"figfet"})
                self.assertIn("figfet/SKILL.md", bundle.namelist())
                bundle.extractall(work)
            # Use only the extracted distribution and the installed Python dependencies.
            script = work / "figfet/scripts/studio.py"
            subprocess.run(
                [
                    sys.executable,
                    "-E",
                    script,
                    "out",
                    "--only",
                    "vco",
                    "--panel",
                    "a",
                    "--columns",
                    "both",
                ],
                cwd=work,
                check=True,
                capture_output=True,
            )
            for name in ("mixer", "bandgap", "shifter"):
                subprocess.run(
                    [sys.executable, "-E", script, "maps", "--only", name],
                    cwd=work,
                    check=True,
                    capture_output=True,
                )
                subprocess.run(
                    [
                        sys.executable,
                        "-E",
                        script.with_name("verify_drawing.py"),
                        f"maps/{name}.pptx",
                        "--example",
                        name,
                    ],
                    cwd=work,
                    check=True,
                    capture_output=True,
                )
            for width, points in (("single", 252), ("double", 504)):
                with ZipFile(work / f"out/vco_a_{width}.pptx") as slide:
                    props = ET.fromstring(slide.read("docProps/core.xml"))
                    self.assertEqual(props.findtext("{*}creator"), "FigFET contributors")
                    size = ET.fromstring(slide.read("ppt/presentation.xml")).find("{*}sldSz")
                    self.assertEqual(int(size.get("cx")), points * 12700)
