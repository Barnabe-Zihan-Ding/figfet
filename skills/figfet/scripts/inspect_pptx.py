#!/usr/bin/env python3
"""Inspect native slide structure and estimate type sizes at the target width."""

import argparse
import json
import math
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile

from artwork_text import flagged_text
from gate_leads import check_gates

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}


def inspect(path, width_mm=None):
    if width_mm is not None and (not math.isfinite(width_mm) or width_mm <= 0):
        raise ValueError("invalid print width")
    with ZipFile(path) as archive:
        if archive.testzip():
            raise ValueError("damaged ZIP entry")
        size = ET.fromstring(archive.read("ppt/presentation.xml")).find("p:sldSz", NS)
        w = int(size.attrib["cx"]) / 36000
        scale = width_mm / w if width_mm else 1
        slides = []
        notes = []
        for item in sorted(archive.namelist()):
            if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", item):
                page = ET.fromstring(archive.read(item))
                for shape in page.findall(".//p:sp", NS):
                    ph = shape.find(".//p:ph", NS)
                    if ph is not None and ph.get("type") in ("sldNum", "hdr", "ftr", "dt"):
                        continue
                    if any((t.text or "").strip() for t in shape.findall(".//a:t", NS)):
                        notes.append(item)
                        break
            if not re.fullmatch(r"ppt/slides/slide\d+\.xml", item):
                continue
            slide = ET.fromstring(archive.read(item))

            def count(tag):
                return len(slide.findall(".//" + tag, NS))

            sizes = [
                round(int(r.get("sz")) / 100 * scale, 2)
                for r in slide.findall(".//a:rPr[@sz]", NS)
            ]
            slides.append(
                dict(
                    file=item,
                    groups=count("p:grpSp"),
                    shapes=count("p:sp") + count("p:cxnSp"),
                    pictures=count("p:pic"),
                    text_runs=count("a:t"),
                    flagged_labels=flagged_text(slide),
                    gate_issues=check_gates(slide),
                    subscripts=sum(
                        int(e.get("baseline")) < 0
                        for e in slide.findall(".//a:rPr[@baseline]", NS)
                    ),
                    explicit_run_pt=sorted(set(sizes)),
                )
            )
        if not slides:
            raise ValueError("no slides found")
        return dict(width_mm=round(w, 2), target_mm=width_mm, slides=slides, notes=notes)


def issues(report, native=False, clean=False):
    problems = []
    if clean and report["notes"]:
        problems.append("speaker notes present")
    for slide in report["slides"]:
        if slide.get("flagged_labels"):
            problems.append(
                slide["file"] + " needs English labels: " + repr(slide["flagged_labels"][:3])
            )
        if native:
            problems.extend(slide.get("gate_issues", []))
        if native and not (slide["groups"] and slide["text_runs"] and slide["shapes"]):
            problems.append(slide["file"] + " lacks groups, text or native shapes")
        if native and slide["pictures"]:
            problems.append(slide["file"] + " contains pictures")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--width-mm", type=float)
    parser.add_argument("--native", action="store_true", help="require groups, text and no p:pic")
    parser.add_argument("--clean", action="store_true", help="flag speaker text")
    args = parser.parse_args()
    try:
        report = inspect(args.deck, args.width_mm)
    except (OSError, BadZipFile, ET.ParseError, ValueError, KeyError, AttributeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    errors = issues(report, args.native, args.clean)
    if errors:
        print("\n".join(errors), file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
