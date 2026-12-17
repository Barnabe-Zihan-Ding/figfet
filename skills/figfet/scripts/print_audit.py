"""Check FigFET's print geometry, approved symbol plates and optional PDF clearances."""

import argparse
from dataclasses import replace
from statistics import median
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree as ET

from native_page import read_page
from inspect_pptx import inspect

HERE = Path(__file__).parent
PROFILE = json.loads((HERE / "print_profile.json").read_text())
COLORS = json.loads((HERE / "palette.json").read_text())
INK = set(COLORS["vector"].values()) | set(COLORS["annotation"].values()) | {"#616161"}
TEXT = INK | {c for row in COLORS["raster_samples"].values() for c in row}


def fingerprints(size, marks):
    groups = {}
    for m in marks:
        key = m.groups[0] if m.groups else "(page)"
        groups.setdefault(key, []).append(m.signature)
    return {k: sha256(repr((size, items)).encode()).hexdigest() for k, items in groups.items()}


def _close(x, y):
    return abs(x - y) <= 0.025


def _match_gate(gate, channel):
    x, y = (abs(a - b) for a, b in zip(gate.center, channel.center))
    return (
        (gate.a[0] == gate.b[0]) == (channel.a[0] == channel.b[0])
        and _close(min(x, y), 0)
        and _close(x if gate.a[0] == gate.b[0] else y, PROFILE["gate_gap"])
    )


def check_geometry(size, marks):
    errors = []
    warnings = []
    rules = PROFILE["stroke"]
    lengths = PROFILE["length"]
    channels = [m for m in marks if m.name == "Channel" and m.kind == "line"]
    gates = [m for m in marks if m.name == "Gate" and m.kind == "line"]
    if len(channels) != len(gates) or sum(m.name == "Source arrow" for m in marks) != len(gates):
        errors.append("MOS channel, gate and source-arrow counts disagree")
    for gate in gates:
        matched = next((ch for ch in channels if _match_gate(gate, ch)), None)
        if matched is None:
            errors.append(f"Gate #{gate.id}: expected a centered 3.5 pt channel gap")
        else:
            channels.remove(matched)
    vertical = [m for m in marks if m.kind == "line" and m.a[0] == m.b[0] and m.solid]
    for m in marks:
        key = f"{m.name} #{m.id}"
        if m.text:
            if not m.runs or any(p < PROFILE["minimum_type"] for p, *_ in m.runs):
                errors.append(key + ": type below print floor or unspecified")
            if any(f != "Arial" or not b or i for _, _, f, b, i, _ in m.runs):
                warnings.append(key + ": review upright Arial Bold")
            if any(c and c not in TEXT for *_, c in m.runs):
                warnings.append(key + ": check text color against the study palette")
            continue
        if m.kind in ("arc", "blockArc", "curvedConnector2", "curvedConnector3"):
            warnings.append(key + ": inspect for a line jump")
        if m.kind == "rect":
            continue
        target = rules.get(m.name)
        if m.name == "Direction" and m.groups and m.groups[-1].startswith("Annotation / "):
            target = PROFILE["arrows"].get(m.groups[-1].split()[-1])
        if m.name == "Conductor":
            if not any(_close(m.stroke, p) for p in PROFILE["conductors"]):
                errors.append(key + ": unexpected wire or supply weight")
            target = m.stroke
        if target is not None:
            if not m.solid or not _close(m.stroke, target):
                errors.append(f"{key}: expected solid {target} pt, saw {m.stroke:.3g}")
            if m.ink not in INK:
                errors.append(f"{key}: unknown structural color {m.ink}")
        if m.name in lengths and not _close(m.length, lengths[m.name]):
            errors.append(key + ": check length at placed width")
        if m.name in ("Channel", "Gate", "Gate lead") and m.a[0] != m.b[0] and m.a[1] != m.b[1]:
            errors.append(key + ": slanted MOS geometry")
        if m.name == "Source arrow":
            x, y, u, v = m.box
            if not (
                _close(min(u - x, v - y), 3.6)
                and _close(max(u - x, v - y), 5.3)
                and m.fill == m.ink
            ):
                errors.append(key + ": malformed source triangle")
        if m.name == "Junction" and (
            m.kind != "ellipse" or m.fill != m.ink or m.fill == "#FFFFFF"
        ):
            errors.append(key + ": expected a filled junction")
        if (
            m.name == "Supply rail" or (m.name == "Conductor" and _close(m.stroke, 1.45))
        ) and "Final-size line weights" not in m.groups:
            x, y, u, v = m.box
            stems = [
                wire.a[0]
                for wire in vertical
                if x <= wire.a[0] <= u and min(abs(y - wire.a[1]), abs(y - wire.b[1])) < 0.002
            ]
            if (
                y != v
                or not stems
                or min(min(stems) - x, u - max(stems)) < PROFILE["rail_overhang"]
            ):
                errors.append(key + ": check horizontal supply and both overhangs")
    return errors, warnings


def proof_warnings(pdf, size, marks):
    """Conservative checks inside actual Poppler word metrics, in print coordinates."""
    root = ET.fromstring(
        subprocess.check_output(["pdftotext", "-bbox", str(Path(pdf).resolve()), "-"], timeout=30)
    )
    pages = root.findall(".//{*}page")
    if len(pages) != 1:
        raise ValueError("expected a one-page proof")
    page = pages[0]
    scale = size[0] / float(page.get("width"))
    if abs(size[1] - float(page.get("height")) * scale) > 0.1:
        raise ValueError("proof aspect ratio differs from the deck")
    wires = [
        m for m in marks if m.name in PROFILE["collision_roles"] and m.kind == "line" and m.solid
    ]
    boxes = []
    issues = []
    for word in page.findall(".//{*}word"):
        x, y, u, v = [scale * float(word.get(k)) for k in ("xMin", "yMin", "xMax", "yMax")]
        label = f"{word.text!r} at {x:.1f},{y:.1f}"
        h = v - y
        y += 0.17 * h
        v -= 0.17 * h
        for left, top, right, bottom, other in boxes:
            if min(u, right) - max(x, left) > 0.55 and min(v, bottom) - max(y, top) > 0.75:
                issues.append(label + " overlaps " + other)
        boxes.append((x, y, u, v, label))
        for m in wires:
            a, b, c, d = m.box
            pad = m.stroke / 2
            if (a == c or b == d) and x < c + pad and u > a - pad and y < d + pad and v > b - pad:
                issues.append(f"{label} touches {m.name} #{m.id}")
    if not boxes:
        raise ValueError("no selectable text in proof")
    return issues


def panel_ratios(marks):
    """Recover isolate()'s uniform scale from the named library, keeping type in print pt."""
    lengths, strokes = PROFILE["length"], PROFILE["stroke"]
    dims = [m.length / lengths[m.name] for m in marks if m.name in lengths and m.kind == "line"]
    samples = [
        m.stroke / strokes[m.name]
        for m in marks
        if m.name in strokes and m.kind != "rect" and m.stroke > 0
    ]
    for m in marks:
        if m.name == "Direction" and m.groups and m.groups[-1].startswith("Annotation / "):
            target = PROFILE["arrows"].get(m.groups[-1].split()[-1])
            if target and m.stroke > 0:
                samples.append(m.stroke / target)
    factor = median(dims) if dims else median(samples) if samples else 1.0
    if factor <= 0:
        raise ValueError("degenerate panel geometry")
    weight = min(1.7, max(0.74, factor))
    return factor, weight


def audit(path, width_mm=None, plate=None, pdf=None, panel=False):
    size, marks = read_page(path, width_mm)
    if panel and plate:
        raise ValueError("compare masters at their original page size")
    factor, weight = panel_ratios(marks) if panel else (1.0, 1.0)

    def normalized(p):
        return tuple(v / factor for v in p)

    checks = (
        [replace(m, a=normalized(m.a), b=normalized(m.b), stroke=m.stroke / weight) for m in marks]
        if panel
        else marks
    )
    errors, warnings = check_geometry(size, checks)
    report = inspect(path, size[0] * 25.4 / 72)
    for slide in report["slides"]:
        errors.extend(slide["gate_issues"])
        errors.extend(str(item) for item in slide["flagged_labels"])
    if plate:
        pinned = PROFILE["plates"][plate]["groups"]
        fresh = fingerprints(size, marks)
        for group in sorted(set(pinned) | set(fresh)):
            if pinned.get(group) != fresh.get(group):
                errors.append("plate differs: " + group)
    if pdf:
        warnings.extend(proof_warnings(pdf, size, marks))
    return dict(
        file=Path(path).name,
        size_pt=size,
        marks=len(marks),
        relative_panel_scale=round(factor, 5) if panel else None,
        errors=errors,
        warnings=warnings,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("deck", type=Path)
    p.add_argument("--width-mm", type=float)
    p.add_argument("--plate", choices=PROFILE["plates"])
    p.add_argument("--pdf", type=Path)
    p.add_argument(
        "--panel",
        action="store_true",
        help="relative device proportions for an isolated panel, with type at actual width",
    )
    p.add_argument("--strict", action="store_true", help="also fail on review warnings")
    args = p.parse_args()
    try:
        report = audit(args.deck, args.width_mm, args.plate, args.pdf, args.panel)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        p.error(str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(int(bool(report["errors"] or args.strict and report["warnings"])))
