"""Compare two single-page PDF proofs at a fixed origin and resolution."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from PIL import Image, ImageChops

from print_audit import PROFILE


def _info(path):
    text = subprocess.check_output(
        ["pdfinfo", "-box", str(path.resolve())], timeout=30, env=dict(os.environ, LC_ALL="C")
    ).decode(errors="replace")
    if not re.search(r"^Pages:\s+1\s*$", text, re.M):
        raise ValueError("compare one figure per PDF")
    return tuple(re.findall(r"^(?:Page size|Page rot|MediaBox|CropBox):[^\n]+", text, re.M))


def _proof(path, dpi):
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "page"
        subprocess.run(
            ["pdftocairo", "-singlefile", "-png", "-r", str(dpi), str(path.resolve()), str(base)],
            check=True,
            timeout=60,
        )
        with Image.open(base.with_suffix(".png")) as im:
            return im.convert("RGB")


def _peak(im):
    r, g, b = im.split()
    return ImageChops.lighter(r, ImageChops.lighter(g, b))


def _count(mask):
    return mask.histogram()[255]


def difference(before, after, tolerance=8):
    if before.size != after.size:
        raise ValueError("raster sizes differ")
    a, b = [
        _peak(ImageChops.invert(im)).point(lambda v: 255 if v > 32 else 0)
        for im in (before, after)
    ]
    change = _peak(ImageChops.difference(before, after)).point(
        lambda v: 255 if v > tolerance else 0
    )
    shared = ImageChops.darker(a, b)
    union = _count(ImageChops.lighter(a, b))
    result = Image.new("RGB", before.size, "white")
    result.paste("#CBCBCB", mask=shared)
    result.paste("#EA700D", mask=change)
    result.paste("#0000FF", mask=ImageChops.darker(change, ImageChops.subtract(a, b)))
    result.paste("#EE0000", mask=ImageChops.darker(change, ImageChops.subtract(b, a)))
    return result, dict(
        size_px=before.size,
        changed_px=_count(change),
        changed_box_px=change.getbbox(),
        ink_iou=_count(shared) / union if union else None,
    )


def compare(reference, candidate, out, dpi=144, tolerance=8, plate=None):
    if not 36 <= dpi <= 600 or not 0 <= tolerance <= 254:
        raise ValueError("use 36 to 600 dpi and a channel tolerance from 0 to 254")
    if out.suffix.lower() != ".png" or out.resolve() in (reference.resolve(), candidate.resolve()):
        raise ValueError("choose a separate .png output")
    if (
        plate
        and hashlib.sha256(reference.read_bytes()).hexdigest()
        != PROFILE["plates"][plate]["pdf_sha256"]
    ):
        raise ValueError("unexpected reference PDF fingerprint")
    if _info(reference) != _info(candidate):
        raise ValueError("page origin, rotation or size changed")
    image, metrics = difference(_proof(reference, dpi), _proof(candidate, dpi), tolerance)
    image.save(out)
    return dict(dpi=dpi, tolerance=tolerance, **metrics)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("reference", "candidate", "out"):
        p.add_argument(key, type=Path)
    p.add_argument("--dpi", type=int, default=144)
    p.add_argument("--tolerance", type=int, default=8)
    p.add_argument("--plate", choices=PROFILE["plates"])
    p.add_argument("--strict", action="store_true")
    a = p.parse_args()
    try:
        metrics = compare(a.reference, a.candidate, a.out, a.dpi, a.tolerance, a.plate)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        p.error(str(exc))
    print(json.dumps(metrics, indent=2))
    raise SystemExit(int(a.strict and metrics["changed_px"] > 0))
