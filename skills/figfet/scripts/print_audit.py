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
    return {
        k: sha256(repr((size, items)).encode()).hexdigest()
        for k, items in groups.items()
    }


def _close(x, y):
    return abs(x - y) <= 0.025


def _match_gate(gate, channel):
    x, y = (abs(a - b) for a, b in zip(gate.center, channel.center))
    return (
        (gate.a[0] == gate.b[0]) == (channel.a[0] == channel.b[0])
        and _close(min(x, y), 0)
        and _close(x if gate.a[0] == gate.b[0] else y, PROFILE["gate_gap"])
    )


def _device_errors(marks):
    """Check placed symbol shapes and internal marks, including mirrors."""
    rules = PROFILE["device_boxes"]
    errors = []
    aliases = {
        "current source": "Source",
        "voltage source": "Source",
        "independent source": "Source",
        "controlled source": "Dependent source",
        "controlled current source": "Dependent source",
        "controlled voltage source": "Dependent source",
        "comparator": "Amplifier",
        "ota": "Amplifier",
        "plate": "Capacitor plate",
    }
    aliases.update({name.lower(): name for name in rules})
    signs = [m for m in marks if m.text in ("+", "−", "-")]
    currents = [m for m in marks if m.name == "Current" and m.kind == "line"]
    leads = [m for m in marks if m.name == "Source lead" and m.kind == "line"]
    heads = [m for m in marks if m.name == "Direction" and m.kind == "custom"]

    plates = [
        m
        for m in marks
        if m.name in ("Plate", "Capacitor plate", "Power plate") and not m.text
    ]
    bars = [m for m in marks if m.name == "Cathode" and not m.text]

    def near(a, b):
        return all(_close(x, y) for x, y in zip(a, b))

    def polarity(x, y, offset):
        return all(
            any(s.text in allowed and near(s.center, (x, y + dy)) for s in signs)
            for dy, allowed in [(-offset, "+"), (offset, "−-")]
        )

    for m in marks:
        if m.text:
            continue
        name = m.name.casefold()
        role = aliases.get(name)
        if name.endswith(" amplifier") and role is None:
            role = "Amplifier"
        if name == "comparator" and not m.vertices and m.groups[-1:] == ("Comparator",):
            continue  # Power and area pie sectors.
        if not role or (role == "Source" and m.kind == "line"):
            continue  # MOS source leads are wires.
        if m.kind == "rect" and role in ("Inductor", "Amplifier"):
            continue  # Named legend swatches or functional blocks.
        kind, width, height, weight = rules[role]
        if m.name == "Plate":
            if m.groups == (
                "N-well photodiode cross section",
                "Junction capacitance",
            ):
                weight = 1.008
        key = f"{m.name} #{m.id}"
        left, t, r, b = m.box
        w, h = r - left, b - t
        if role in ("Diode", "Resistor", "Capacitor plate", "Power plate") and h > w:
            width, height = height, width
        if (
            m.kind != kind
            or not near((w, h), (width, height))
            or not m.solid
            or not _close(m.stroke, weight)
        ):
            errors.append(
                f"{key}: expected {kind} {width:g} x {height:g} pt, "
                f"{weight:g} pt outline at placed size"
            )
            continue
        if role in ("Capacitor plate", "Power plate"):
            gap = 4 if role == "Power plate" else 5.2
            x, y = m.center
            if not any(
                a.groups == m.groups
                and a.name == m.name
                and near(
                    (abs(a.center[0] - x), abs(a.center[1] - y)),
                    (gap, 0) if h > w else (0, gap),
                )
                and near((a.box[2] - a.box[0], a.box[3] - a.box[1]), (w, h))
                for a in plates
            ):
                errors.append(f"{key}: expected parallel plate at {gap} pt spacing")
        if role == "Diode":
            ends = set(m.vertices)
            if h > w:
                bar = (r, t, r, b) if (1, 0.5) in ends else (left, t, left, b)
            else:
                bar = (left, b, r, b) if (0.5, 1) in ends else (left, t, r, t)
            if not any(near(a.box, bar) and _close(a.stroke, 1.2) for a in bars):
                errors.append(key + ": check diode cathode bar")
        if role == "Upright amplifier":
            if m.vertices != ((0,1),(0.5,0),(1,1),(0,1)):
                errors.append(key + ": expected a centered upright triangle")
            offsets = {k: next((p.text for p in signs if near(p.center, (m.center[0]+k,b-5))), None)
                       for k in (-9,9)}
            if set(offsets.values()) not in ({"−","+"},{"-","+"}):
                errors.append(key + ": check upright amplifier input polarity")
        if role in ("Amplifier", "Inverter", "Gate driver"):
            base = m.vertices[0][0] if m.vertices else None
            expected = (
                ((base, 0), (1 - base, 0.5), (base, 1), (base, 0))
                if base in (0, 1)
                else None
            )
            if m.vertices != expected:
                errors.append(
                    key + ": expected a centered triangular tip and vertical base"
                )
            elif role == "Amplifier":
                x = r - 5 if base else left + 5
                y = m.center[1]
                if not (polarity(x, y, 9) or polarity(x, y, -9)):
                    errors.append(
                        key
                        + ": amplifier polarity marks must align with inputs at ±9 pt"
                    )
        if role == "Current source":
            x, y = m.center
            # The two lead ends remain on the routing grid at y ± 10 pt.
            for d in (-1, 1):
                ends = (
                    x,
                    min(y + d * 10, y + d * 6.75),
                    x,
                    max(y + d * 10, y + d * 6.75),
                )
                if not any(near(a.box, ends) for a in leads):
                    errors.append(key + ": check lead from terminal to source ring")
            shaft = any(
                near(a.a, (x, y - 5))
                and near(a.b, (x, y + 0.3))
                and _close(a.stroke, 0.75)
                and a.solid
                for a in currents
            )
            head = any(
                near(a.box, (x - 1.9, y - 0.4, x + 1.9, y + 5))
                and {(round(u,4),round(v,4)) for u,v in a.vertices} == {(0, 0), (1, 0), (0.5, 1)}
                and a.fill == a.ink
                and bool(a.ink)
                for a in heads
            )
            if not (head and shaft):
                errors.append(
                    key + ": check centered downward current arrow and 0.75 pt shaft"
                )
        if role in ("Source", "Dependent source"):
            x, y = m.center
            if role == "Dependent source" and set(m.vertices) != {
                (0.5, 0),
                (0, 0.5),
                (1, 0.5),
                (0.5, 1),
            }:
                errors.append(key + ": expected a diamond with centered terminals")
            if polarity(x, y, 4) and "current" not in name:
                continue
            if role == "Source":
                errors.append(
                    key
                    + ": independent current sources use a 13.5 pt ring, voltage sources need signs"
                )
                continue
            shaft = any(
                near(a.a, (x, y - 6.4))
                and near(a.b, (x, y + 3.4))
                and _close(a.stroke, 1.05)
                and a.solid
                for a in currents
            )
            head = any(
                near(a.box, (x - 1.8, y + 2.4, x + 1.8, y + 6.4))
                and {(round(u,4),round(v,4)) for u,v in a.vertices} == {(0, 0), (1, 0), (0.5, 1)}
                and a.fill == a.ink
                and bool(a.ink)
                for a in heads
            )
            if not shaft or not head or "voltage" in name:
                errors.append(
                    key + ": check centered downward current arrow or voltage signs"
                )
    return errors


def check_geometry(size, marks):
    errors = _device_errors(marks)
    warnings = []
    returns = [
        m
        for m in marks
        if m.kind == "line"
        and m.name in ("Wire", "Signal", "Conductor")
        and m.a[1] == m.b[1]
    ]
    for bar in marks:
        if bar.name == "Ground" and bar.kind == "line" and bar.length > 8:
            if any(
                _close(m.a[1], bar.a[1])
                and m.box[0] <= bar.box[2]
                and m.box[2] >= bar.box[0]
                for m in returns
            ):
                errors.append(
                    f"Ground #{bar.id}: place shared returns above the ground bar with a vertical stem"
                )
    rules = PROFILE["stroke"]
    lengths = PROFILE["length"]
    channels = [m for m in marks if m.name == "Channel" and m.kind == "line"]
    gates = [m for m in marks if m.name == "Gate" and m.kind == "line"]
    if len(channels) != len(gates) or sum(
        m.name == "Source arrow" for m in marks
    ) != len(gates):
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
        if (
            m.name == "Direction"
            and m.groups
            and m.groups[-1].startswith("Annotation / ")
        ):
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
        if (
            m.name in ("Channel", "Gate", "Gate lead")
            and m.a[0] != m.b[0]
            and m.a[1] != m.b[1]
        ):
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
            m.name == "Supply rail"
            or (m.name == "Conductor" and _close(m.stroke, 1.45))
        ) and "Final-size line weights" not in m.groups:
            x, y, u, v = m.box
            stems = [
                wire.a[0]
                for wire in vertical
                if x <= wire.a[0] <= u
                and min(abs(y - wire.a[1]), abs(y - wire.b[1])) < 0.002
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
        subprocess.check_output(
            ["pdftotext", "-bbox", str(Path(pdf).resolve()), "-"], timeout=30
        )
    )
    pages = root.findall(".//{*}page")
    if len(pages) != 1:
        raise ValueError("expected a one-page proof")
    page = pages[0]
    scale = size[0] / float(page.get("width"))
    if abs(size[1] - float(page.get("height")) * scale) > 0.1:
        raise ValueError("proof aspect ratio differs from the deck")
    wires = [
        m
        for m in marks
        if m.name in PROFILE["collision_roles"] and m.kind == "line" and m.solid
    ]
    boxes = []
    issues = []
    for word in page.findall(".//{*}word"):
        x, y, u, v = [
            scale * float(word.get(k)) for k in ("xMin", "yMin", "xMax", "yMax")
        ]
        label = f"{word.text!r} at {x:.1f},{y:.1f}"
        h = v - y
        y += 0.17 * h
        v -= 0.17 * h
        for left, top, right, bottom, other in boxes:
            if (
                min(u, right) - max(x, left) > 0.55
                and min(v, bottom) - max(y, top) > 0.75
            ):
                issues.append(label + " overlaps " + other)
        boxes.append((x, y, u, v, label))
        for m in wires:
            a, b, c, d = m.box
            pad = m.stroke / 2
            if (
                (a == c or b == d)
                and x < c + pad
                and u > a - pad
                and y < d + pad
                and v > b - pad
            ):
                issues.append(f"{label} touches {m.name} #{m.id}")
    if not boxes:
        raise ValueError("no selectable text in proof")
    return issues


def panel_ratios(marks):
    """Recover isolate()'s uniform scale from the named library, keeping type in print pt."""
    lengths, strokes = PROFILE["length"], PROFILE["stroke"]
    dims = [
        m.length / lengths[m.name]
        for m in marks
        if m.name in lengths and m.kind == "line"
    ]
    if not dims:
        # A large isolated symbol can reach the panel stroke cap. Its body
        # still scales uniformly, so recover scale from actual dimensions.
        boxes = PROFILE["device_boxes"]
        for m in marks:
            role = "Capacitor plate" if m.name == "Plate" else m.name
            if m.text or role not in boxes:
                continue
            kind,width,height,_ = boxes[role]
            if m.kind == kind:
                x,y,u,v = m.box
                dims.append(max(u-x,v-y)/max(width,height))
    samples = [
        m.stroke / strokes[m.name]
        for m in marks
        if m.name in strokes and m.kind != "rect" and m.stroke > 0
    ]
    for m in marks:
        if (
            m.name == "Direction"
            and m.groups
            and m.groups[-1].startswith("Annotation / ")
        ):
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
        [
            replace(m, a=normalized(m.a), b=normalized(m.b), stroke=m.stroke / weight)
            for m in marks
        ]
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
