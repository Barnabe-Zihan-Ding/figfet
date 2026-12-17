"""Audit standalone FigFET circuit artwork at its intended publication width.

Pass --width-mm for a scaled editing canvas. Use --pdf with a matching one-page
proof to check Poppler word boxes. Repeat --allow only for additions the author
requested. Overrides never disable type, English, color or collision checks.
This checks native artwork, without inferring connectivity or reading bitmaps.
"""

import argparse
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from artwork_text import unsupported
from colors import DATA
from circuit_routes import inspect_routes
from native_page import NS, read_page
from inspect_pptx import inspect, issues
from print_audit import check_geometry, proof_warnings

VECTOR = DATA["vector"]
PATHS = {
    "signal": ("emphasis",),
    "opposed": ("contrast", "emphasis"),
    "paired": ("second_path", "emphasis"),
}
NEUTRAL = {VECTOR[k] for k in ("secondary", "inactive", "guide")}
PALETTE = NEUTRAL | {VECTOR[k] for k in ("ink", "paper", "emphasis", "contrast", "second_path")}
EXCEPTIONS = {
    "return": "an intentional outer gate feedback route after reviewing the shorter path",
    "header": "an explicitly requested standalone heading",
    "footer": "a requested explanation or key below the circuit",
    "separator": "a requested long neutral dividing rule",
    "annotation": "the additional FigFET annotation fills and green cancellation mark",
}
LABEL = re.compile(
    r"(?:[A-ZΦΩµ0-9+−±./()=<>-]{1,9}|[VvIiMLRCQΦ][a-z0-9+−±.\-]{1,6}|[0-9.]+ ?[a-zA-ZµΩ]{1,3})"
)
STAGE = re.compile(r"\b(stage|phase)\s*(?:[a-z]|[0-9]+|[ivx]+)\b", re.I)


def _objects(path):
    # read_page already validated the one-slide relationship and object types.
    with ZipFile(path) as z:
        name = next(n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n))
        slide = ET.fromstring(z.read(name))
    objects = {}
    for node in slide.findall(".//p:sp", NS) + slide.findall(".//p:cxnSp", NS):
        ident = node.find("./*/p:cNvPr", NS)
        objects[int(ident.get("id"))] = node
    return slide.find("p:cSld/p:bg", NS), objects


def _paint(node, role, permitted, key, errors):
    """Accept only unmodified, opaque sRGB or explicitly unfilled shapes."""
    if node is None:
        return
    if any(
        node.find("a:" + k, NS) is not None for k in ("gradFill", "blipFill", "pattFill", "grpFill")
    ):
        errors.append(f"{key} {role}: use a flat RGB color")
    paint = node.find("a:solidFill", NS)
    if paint is None:
        return
    rgb = paint.find("a:srgbClr", NS)
    if rgb is None or len(paint) != 1 or len(rgb):
        errors.append(f"{key} {role}: use explicit opaque RGB without effects")
    else:
        color = "#" + rgb.get("val", "").upper()
        if color not in permitted:
            errors.append(f"{key} {role}: off-palette {color}")


def _type(node, m, palette, key, errors):
    texts = [r for r in node.findall(".//a:r", NS) if r.findtext("a:t", "", NS)]
    if not texts or not m.runs or any(r.find("a:rPr", NS) is None for r in texts):
        errors.append(f"{key} text: specify type and ink on every run")
    for run in node.findall(".//a:rPr", NS):
        _paint(run, "text", palette, key, errors)
    for points, _, font, bold, italic, color in m.runs:
        if not color:
            errors.append(f"{key} text: missing explicit RGB ink")
        if font != "Arial" or not bold or italic:
            errors.append(f"{key} text: use upright Arial Bold")
        # FigFET uses a lowered run at the same nominal font size as its base.
        if points < 7.05:
            errors.append(f"{key} undersized label: {points:g} pt")
        if points > 8.25:
            errors.append(f"{key} oversized label or stage heading: {points:g} pt")
    if any(r.find("a:rPr/a:solidFill", NS) is None for r in texts):
        errors.append(f"{key} text: apply explicit ink to visible glyphs")
    if unsupported(m.text):
        errors.append(f"{key} text: use English labels")
    if "_" in m.text:
        errors.append(f"{key} text: replace visible underscores with lowered runs")


def _rule(m, size):
    a, b, c, d = m.box
    return m.kind in ("line", "straightConnector1", "rect", "custom") and (
        (d - b <= 1.6 and c - a >= size[0] * 0.34) or (c - a <= 1.6 and d - b >= size[1] * 0.45)
    )


def _outside(m, structure, size):
    """Classify free-standing prose. Preserve short node labels and enclosed block names."""
    x, y = m.center
    height = size[1]
    text = " ".join(m.text.split())
    if not text:
        return
    for obj in structure:
        if obj.kind in ("rect", "roundRect"):
            a, b, c, d = obj.box
            if a < x < c and b < y < d:
                return
    words = re.findall(r"[A-Za-z]{2,}", text)
    prose = len(words) >= 2 or STAGE.search(text) or len(text) > 12
    if not prose and (not words or LABEL.fullmatch(text)):
        return
    top = min((obj.box[1] for obj in structure), default=height)
    bottom = max((obj.box[3] for obj in structure), default=0)
    if y < top or (y < height * 0.19 and prose):
        return "header"
    if y > bottom or (y > height * 0.79 and prose):
        return "footer"


def _collisions(marks):
    """Test central ink only for centered native labels. Full clearance needs --pdf."""
    wires = [
        m for m in marks if m.kind == "line" and m.solid and (m.a[0] == m.b[0] or m.a[1] == m.b[1])
    ]
    labels = []
    for m in marks:
        if not m.text.strip() or not m.runs:
            continue
        x, y = m.center
        points = m.runs[0][0]
        a, b, c, d = m.box
        # Stay inside the expected ink, rather than using padded text frames.
        dx = min((c - a) * 0.35, points * 0.14 * len(m.text.strip()))
        dy = min((d - b) * 0.22, points * 0.27)
        for u, v, du, dv, ident in labels:
            if abs(x - u) < dx + du and abs(y - v) < dy + dv:
                yield f"label #{m.id} overlaps label #{ident}"
        labels.append((x, y, dx, dy, m.id))
        for wire in wires:
            a, b, c, d = wire.box
            if a < x + dx and x - dx < c and b < y + dy and y - dy < d:
                yield f"label #{m.id} intersects stroke #{wire.id}"


def audit(path, width_mm=None, pdf=None, allow=(), paths=None):
    """Return a deterministic report. A nonempty errors list fails the standalone profile."""
    path = Path(path)
    allow = set(allow)
    if not allow.issubset(EXCEPTIONS):
        raise ValueError("unknown annotation override")
    if paths is not None and paths not in PATHS:
        raise ValueError("unknown circuit path role")
    size, marks = read_page(path, width_mm)
    background, objects = _objects(path)
    errors = issues(inspect(path, width_mm), native=True, clean=True)
    exceptions = []
    palette = set(PALETTE)
    fills = set(PALETTE)
    if "annotation" in allow:
        palette.add(VECTOR["cancellation"])
        fills |= palette | set(DATA["annotation"].values())
    if background is not None:
        props = background.find("p:bgPr", NS)
        if props is None or props.find("a:solidFill", NS) is None:
            errors.append("background: require plain white paper")
        _paint(props, "background", {VECTOR["paper"]}, "slide", errors)
    structure = [
        m
        for m in marks
        if not m.text
        and m.name not in ("Arrowhead", "Direction", "Guide")
        and not (m.ink in NEUTRAL and _rule(m, size))
    ]
    if not structure:
        errors.append("no native circuit structure")
    for m in marks:
        node = objects[m.id]
        key = f"{m.name} #{m.id}"
        props = node.find("p:spPr", NS)
        # Styles may still reference a theme when a direct RGB or noFill wins.
        # Flag theme effects and active inherited color only.
        for ref, layer in (("fillRef", props), ("lnRef", props.find("a:ln", NS))):
            rule = node.find("p:style/a:" + ref, NS)
            if rule is None or rule.get("idx") == "0":
                continue
            if layer is None or all(
                layer.find("a:" + k, NS) is None for k in ("noFill", "solidFill")
            ):
                errors.append(f"{key} inherited {ref}: specify RGB or no fill")
        effect = node.find("p:style/a:effectRef", NS)
        if (effect is not None and effect.get("idx") != "0") or props.findall("a:effectLst/*", NS):
            errors.append(f"{key} effect: remove shadows and decorative effects")
        _paint(props, "fill", fills, key, errors)
        _paint(props.find("a:ln", NS), "stroke", palette, key, errors)
        if m.kind in ("line", "straightConnector1") and not m.ink:
            errors.append(f"{key} stroke: missing explicit RGB ink")
        if m.text:
            _type(node, m, palette, key, errors)
            role = _outside(m, structure, size)
        elif _rule(m, size) and (m.ink in NEUTRAL or m.fill in NEUTRAL):
            role = "separator"
        else:
            role = None
        if role:
            target = exceptions if role in allow else errors
            target.append(
                f"{key} {role}: "
                + ("authorized" if role in allow else "remove unless explicitly requested")
            )
    errors.extend(check_geometry(size, marks)[0])
    errors.extend(_collisions(marks))
    corners, detours = inspect_routes(marks)
    errors.extend(corners)
    (exceptions if "return" in allow else errors).extend(detours)
    # Text alone cannot substitute for a highlighted wire or current arrow.
    for role in PATHS.get(paths, ()):
        color = VECTOR[role]
        if not any(
            m.kind == "line" and m.ink == color and m.solid and m.length >= 6 for m in marks
        ):
            errors.append(f"{paths}: missing path in {color}")
        if not any(m.text and any(run[-1] == color for run in m.runs) for m in marks):
            errors.append(f"{paths}: missing matching label in {color}")
    if pdf:
        errors.extend(proof_warnings(pdf, size, marks))
    return dict(
        file=path.name,
        size_pt=size,
        labels=sum(bool(m.text) for m in marks),
        colors=sorted(palette),
        paths=paths,
        allow=sorted(allow),
        exceptions=exceptions,
        proof_checked=pdf is not None,
        errors=list(dict.fromkeys(errors)),
    )


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        epilog="Overrides: " + ". ".join(f"{k} permits {v}" for k, v in EXCEPTIONS.items()),
    )
    p.add_argument("deck", type=Path)
    p.add_argument("--width-mm", type=float, help="Width at manuscript placement")
    p.add_argument("--paths", choices=PATHS, help="Require the named path inks and direct labels")
    p.add_argument("--pdf", type=Path, help="Single-page proof rendered from this deck")
    p.add_argument(
        "--allow",
        action="append",
        choices=EXCEPTIONS,
        default=[],
        help="Only when expressly requested. Repeat for separate elements.",
    )
    args = p.parse_args()
    try:
        report = audit(args.deck, args.width_mm, args.pdf, args.allow, args.paths)
    except (
        OSError,
        KeyError,
        ValueError,
        BadZipFile,
        ET.ParseError,
        subprocess.SubprocessError,
    ) as exc:
        p.error(str(exc))
    print(json.dumps(report, indent=2))
    return int(bool(report["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
