#!/usr/bin/env python3
"""Export trusted example decks through LibreOffice, preserving originals."""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from PIL import Image, ImageChops
from lxml import etree as ET


from artwork_text import check_slide, require_english
from artwork_audit import PATHS, audit as audit_circuit


def proof_copy(src, dest, ratio):
    # Baseline runs shrink differently in Impress and PowerPoint. Modify
    # only this temporary copy. The editable source retains native scripts.
    with ZipFile(src) as original, ZipFile(dest, "w") as out:
        for item in original.infolist():
            data = original.read(item)
            if item.filename.startswith("ppt/slides/slide") and item.filename.endswith(".xml"):
                root = ET.fromstring(data)
                check_slide(root)
                for e in root.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}rPr"):
                    if int(e.get("baseline", "0")) < 0 and e.get("sz"):
                        e.set("sz", str(round(int(e.get("sz")) * ratio)))
                data = ET.tostring(root, xml_declaration=True, encoding="utf-8", standalone=True)
            out.writestr(item, data)


def check_pdf(path):
    """Check page count, text, embedded fonts and vector-only content using Poppler."""

    def output(*args):
        return subprocess.check_output(args, timeout=60)

    root = ET.fromstring(
        output("pdftotext", "-bbox", str(path), "-"),
        ET.XMLParser(resolve_entities=False),
    )
    pages = root.findall(".//{*}page")
    if len(pages) != 1:
        raise ValueError(f"{path.name}: expected one page, found {len(pages)}")
    page = pages[0]
    words = page.findall(".//{*}word")
    if not any((word.text or "").strip() for word in words):
        raise ValueError(f"{path.name}: no selectable text")
    width, height = float(page.get("width")), float(page.get("height"))
    # Glyph metrics can overhang the painted ink by a fraction of a point.
    for word in words:
        require_english(word.text or "")
        if (
            min(float(word.get("xMin")), float(word.get("yMin"))) < -0.5
            or float(word.get("xMax")) > width + 0.5
            or float(word.get("yMax")) > height + 0.5
        ):
            raise ValueError(f"{path.name}: text outside page near {word.text!r}")

    # Skip the heading and rule. The rightmost columns are emb, sub, uni, ID and generation.
    fonts = output("pdffonts", str(path)).decode(errors="replace").splitlines()[2:]
    if not fonts:
        raise ValueError(f"{path.name}: no fonts found")
    for row in fonts:
        fields = row.split()
        if len(fields) < 5 or fields[-5] != "yes":
            raise ValueError(f"{path.name}: expected embedded font in {row!r}")
    if any(line.strip() for line in output("pdfimages", "-list", str(path)).splitlines()[2:]):
        raise ValueError(f"{path.name}: bitmap detected in vector figure")


def check_png(path, width_px):
    """Reject transparent pixels, blank images and ink touching the page edge."""
    with Image.open(path) as image:
        if image.format != "PNG" or image.width != width_px:
            raise ValueError(f"{path.name}: expected a {width_px}-pixel-wide PNG")
        if image.convert("RGBA").getchannel("A").getextrema() != (255, 255):
            raise ValueError(f"{path.name}: preview is not opaque")
        white = Image.new("RGB", image.size, "white")
        ink = ImageChops.difference(image.convert("RGB"), white).getbbox()
        if ink is None:
            raise ValueError(f"{path.name}: blank preview")
        if not (ink[0] > 0 and ink[1] > 0 and ink[2] < image.width and ink[3] < image.height):
            raise ValueError(f"{path.name}: expected white margins, check for clipped artwork")


def render(
    folder,
    keys,
    ratio=0.675 / 0.58,
    *,
    width_px=1600,
    proof_px=None,
    check=False,
    circuit=False,
    width_mm=None,
    paths=None,
):
    if not circuit and (paths is not None or width_mm is not None):
        raise ValueError("use --circuit with --width-mm or --paths")
    check = check or circuit

    def require_artwork(key, proof=None):
        report = audit_circuit(folder / (key + ".pptx"), width_mm, proof, paths=paths)
        if report["errors"]:
            raise ValueError(f"{key}: " + " | ".join(report["errors"][:10]))

    if width_px <= 0 or (proof_px is not None and not 0 < proof_px < width_px):
        raise ValueError("width-px must be positive and proof-px must be smaller and positive")
    keys = list(dict.fromkeys(keys))
    if not keys or any(not key or Path(key).name != key for key in keys):
        raise ValueError("expected one or more deck names without paths")
    if proof_px and any(key + ".proof" in keys for key in keys):
        raise ValueError("a .proof.png name conflicts with another deck's preview")
    if circuit:
        for key in keys:
            require_artwork(key)
    required = ["soffice", "pdftocairo"]
    if check:
        required.extend(["pdftotext", "pdffonts", "pdfimages"])
    missing = [tool for tool in required if not shutil.which(tool)]
    if missing:
        raise SystemExit(
            "Install LibreOffice and Poppler. Missing from PATH: " + ", ".join(missing)
        )
    with tempfile.TemporaryDirectory() as work:
        base = Path(work).resolve()
        for key in keys:
            proof_copy(folder / (key + ".pptx"), base / (key + ".pptx"), ratio)
        subprocess.run(
            [
                "soffice",
                "-env:UserInstallation=" + (base / "profile").as_uri(),
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(base),
                *[str(base / (key + ".pptx")) for key in keys],
            ],
            check=True,
            timeout=120,
        )
        previews = [("", width_px)]
        if proof_px:
            previews.append((".proof", proof_px))
        outputs = []
        for key in keys:
            pdf = base / (key + ".pdf")
            if not pdf.is_file():
                raise ValueError(f"{key}.pptx: LibreOffice did not produce a PDF")
            if check:
                check_pdf(pdf)
            if circuit:
                require_artwork(key, pdf)
            outputs.append(pdf)
            for suffix, width in previews:
                # Draw each size directly from the PDF, even for portrait figures.
                stem = key + suffix
                subprocess.run(
                    [
                        "pdftocairo",
                        "-singlefile",
                        "-png",
                        "-scale-to-x",
                        str(width),
                        "-scale-to-y",
                        "-1",
                        str(pdf),
                        str(base / stem),
                    ],
                    check=True,
                    timeout=60,
                )
                png = base / (stem + ".png")
                if check:
                    check_png(png, width)
                outputs.append(png)
        # Validate the entire batch before replacing any previous exports. A
        # temporary sibling also avoids following an existing export symlink.
        with tempfile.TemporaryDirectory(dir=folder) as staging:
            for output in outputs:
                staged = Path(staging) / output.name
                shutil.copyfile(output, staged)
                staged.replace(folder / output.name)
        if check:
            print(f"Checked {len(keys)} vector PDF(s) and {len(keys) * len(previews)} PNG(s).")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("decks", nargs="+", type=Path)
    p.add_argument(
        "--sub-scale",
        type=float,
        default=0.675 / 0.58,
        help="1 disables subscript compensation",
    )
    p.add_argument(
        "--width-px",
        type=int,
        default=1600,
        help="preview width in pixels (default: 1600)",
    )
    p.add_argument("--proof-px", type=int, help="also export a smaller .proof.png at this width")
    p.add_argument(
        "--check",
        action="store_true",
        help="require single-page vector PDFs with selectable text and embedded fonts, and opaque PNGs with clear white margins",
    )
    p.add_argument(
        "--circuit",
        action="store_true",
        help="require native circuit styling and a clean proof before export (implies --check)",
    )
    p.add_argument("--width-mm", type=float, help="circuit width at manuscript placement")
    p.add_argument("--paths", choices=PATHS, help="require matching circuit path and label colors")
    args = p.parse_args()
    if not 0.5 <= args.sub_scale <= 2:
        p.error("sub-scale must be between 0.5 and 2")
    try:
        for directory in sorted(set(f.parent for f in args.decks)):
            render(
                directory,
                [f.stem for f in args.decks if f.parent == directory],
                args.sub_scale,
                width_px=args.width_px,
                proof_px=args.proof_px,
                check=args.check,
                circuit=args.circuit,
                width_mm=args.width_mm,
                paths=args.paths,
            )
    except (
        BadZipFile,
        OSError,
        ValueError,
        ET.XMLSyntaxError,
        subprocess.SubprocessError,
    ) as exc:
        p.error(str(exc))
