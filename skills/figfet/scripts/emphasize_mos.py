"""Enlarge one vertical FigFET MOS on a copy of the complete drawing."""

import argparse
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from pptx import Presentation

from focus_device import select
from inspect_pptx import inspect, issues
from native_page import read_page
from panels import _leaves, _regroup
from print_audit import check_geometry, proof_warnings
from routing import _intersects, _rect, place_label
from symbols import canvas, fet


def _same(actual, expected):
    """Allow EMU rounding only. Geometry edits cannot change the style or symbol."""
    if (
        math.dist(actual.a, expected.a) > 0.0002
        or math.dist(actual.b, expected.b) > 0.0002
        or abs(actual.stroke - expected.stroke) > 0.0002
        or replace(
            actual, a=expected.a, b=expected.b, stroke=expected.stroke, signature=expected.signature
        )
        != expected
    ):
        raise ValueError(f"geometry or style mismatch at #{actual.id} {actual.name}")


def _device(marks, selected, scratch):
    items = [m for m in marks if m.id in selected]
    labels = [m for m in items if m.text]
    body = [m for m in items if not m.text]
    if (
        len({m.groups for m in items}) != 1
        or len(body) != 8
        or len(labels) > 1
        or (labels and not re.fullmatch(r"M[A-Za-z0-9_]+", labels[0].text))
    ):
        raise ValueError("select one vertical three-terminal MOS and at most its device ID")
    # Render a canonical symbol with the same orientation. Check all eight primitives,
    # including the source triangle and its position, rather than trusting group names.
    ch, _, gate, first, _, _, _, _ = body
    x, y = first.a[0], gate.b[1]
    reverse = ch.a[1] > ch.b[1]
    pmos = first.name == "Source"
    ref, shapes = canvas(72, 72)
    fet(shapes, 36, 36, pmos, 1 if gate.b[0] > x else -1, reverse=reverse)
    ref.save(scratch)
    _, model = read_page(scratch, 25.4)

    def local(p):
        return x + p[0] - 36, y + p[1] - 36

    for m, standard in zip(body, model):
        _same(
            m, replace(standard, id=m.id, groups=m.groups, a=local(standard.a), b=local(standard.b))
        )
    return body, labels, (x, y)


def _pins(body):
    return {body[3].name[0]: body[3].a, "G": body[2].b, body[5].name[0]: body[5].a}


def _gate_clearance(marks, selected, wire, pin, far):
    """Measure to the first tap or port, leaving undotted interior crossings alone."""
    length = wire.length
    x, y = pin
    for m in marks:
        if m.id in selected or m.id == wire.id:
            continue
        if m.name in ("Junction", "Port", "Contact"):
            points = (m.center,)
        elif m.kind == "line" and m.solid:
            points = (m.a, m.b)
        else:
            continue
        for u, v in points:
            if abs(v - y) <= 0.0002 and (u - x) * (u - far[0]) <= 0:
                length = min(length, abs(u - x))
    return length


def _leads(marks, selected, body, center):
    leads = {}
    for name, pin in _pins(body).items():
        touching = [
            m for m in marks if m.id not in selected and m.kind == "line" and pin in (m.a, m.b)
        ]
        if len(touching) != 1:
            raise ValueError(f"{name}: require one unambiguous straight lead")
        wire = touching[0]
        far = wire.b if wire.a == pin else wire.a
        axis = 0 if name == "G" else 1
        if (
            wire.name not in ("Conductor", "Wire", "Signal")
            or not wire.solid
            or wire.ink in ("", "#FFFFFF")
            or abs(wire.stroke - 0.75) > 0.002
            or far[1 - axis] != pin[1 - axis]
            or (pin[axis] - center[axis]) * (far[axis] - pin[axis]) <= 0
        ):
            raise ValueError(f"{name}: require an outward standard straight lead")
        minimum = 4 * body[2].length if name == "G" else 2
        if wire.length + 0.0002 < minimum or (
            name == "G" and _gate_clearance(marks, selected, wire, pin, far) + 0.0002 < 6
        ):
            raise ValueError(f"{name}: insufficient lead clearance")
        leads[name] = wire, far
    return leads


def _clear(size, body, others):
    """Reject intrusions, including junctions in the portion consumed by the larger body."""
    x = [v for m in body for v in (m.a[0], m.b[0])]
    y = [v for m in body for v in (m.a[1], m.b[1])]
    box = (min(x), min(y), max(x), max(y))
    if min(box[0], box[1], size[0] - box[2], size[1] - box[3]) < 1:
        raise ValueError("device would clip the page")
    for m in others:
        if _intersects(m.a, m.b, _rect(box, m.stroke / 2 + 0.7)):
            raise ValueError(f"device clearance at #{m.id} {m.name}: reflow first")


def _layout(size, marks, selected, scale, scratch):
    body, labels, center = _device(marks, selected, scratch)
    leads = _leads(marks, selected, body, center)
    external = {w.id for w, _ in leads.values()}
    neighbors = [m for m in marks if m.id not in selected | external]
    _clear(size, body, neighbors + labels)

    def zoom(p):
        return tuple(c + scale * (x - c) for c, x in zip(center, p))

    grown = [replace(m, a=zoom(m.a), b=zoom(m.b)) for m in body]
    _clear(size, grown, neighbors)
    changes = {m.id: m for m in grown}
    pins = _pins(body)
    for name, (wire, _) in leads.items():
        changes[wire.id] = (
            replace(wire, a=zoom(wire.a)) if wire.a == pins[name] else replace(wire, b=zoom(wire.b))
        )
    if labels:
        label = labels[0]
        x, y, r, b = label.box
        anchor = place_label(
            (r - x, b - y),
            [label.center, zoom(label.center)],
            boxes=[_rect(m.box, m.stroke / 2) for m in [*neighbors, *changes.values()]],
            clearance=0.75,
            bounds=(0, 0, *size),
        )
        if anchor != label.center:
            dx, dy = (u - v for u, v in zip(anchor, label.center))
            changes[label.id] = replace(label, a=(x + dx, y + dy), b=(r + dx, b + dy))
    return changes, leads, center


def emphasize(source, out, group, scale, *, width_mm=None, render=False):
    """Allow a single local size exception, keeping the slide and all print weights fixed."""
    if not math.isfinite(scale) or not 1 < scale <= 1.35:
        raise ValueError("choose 1 < scale <= 1.35")
    source, out = Path(source), Path(out)
    if out.exists() or out.is_symlink():
        raise ValueError("choose a new output directory")
    data = source.read_bytes()
    size, marks = read_page(source, width_mm)
    errors = issues(inspect(source), native=True, clean=True)
    for messages in check_geometry(size, marks):
        errors.extend(messages)
    if errors:
        raise ValueError("check the original: " + " | ".join(errors[:4]))
    deck = Presentation(BytesIO(data))
    shapes = deck.slides[0].shapes
    objects = {obj.shape_id: obj for obj in _leaves(shapes)}
    if shapes._spTree.xpath(".//a:stCxn|.//a:endCxn"):
        raise ValueError("automatic connector anchors are unsupported")
    selected, chosen = select(shapes, [group])
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        changes, leads, center = _layout(size, marks, selected, scale, Path(tmp) / "model.pptx")
        # Round endpoints, not lengths, so adjacent shapes share the same integer EMU.
        for ident, m in changes.items():
            obj = objects[ident]
            if obj.rotation:
                raise ValueError("select unrotated shapes")
            x, y, r, b = [round(v * deck.slide_width / size[0]) for v in m.box]
            obj.left, obj.top, obj.width, obj.height = x, y, r - x, b - y
        _regroup(shapes)
        staging = Path(tmp) / "result"
        staging.mkdir()
        file = staging / "emphasis.pptx"
        deck.save(file)
        new_size, actual = read_page(file, width_mm)
        if size != new_size or [m.id for m in marks] != [m.id for m in actual]:
            raise ValueError("slide size or shape order changed")
        for before, after in zip(marks, actual):
            if before.id in changes:
                _same(after, changes[before.id])
            elif before != after:
                raise ValueError(f"unrelated mark #{after.id} changed")
        body = [m for m in actual if m.id in selected and not m.text]
        pins = _pins(body)
        connections = _leads(actual, selected, body, center)
        for pin, (wire, far) in connections.items():
            if (wire.id, far) != (leads[pin][0].id, leads[pin][1]):
                raise ValueError(f"{pin}: changed external connection")
        _clear(size, body, [m for m in actual if m.id not in changes or m.text])
        errors = issues(inspect(file), native=True, clean=True)
        if errors:
            raise ValueError(" | ".join(errors[:4]))
        if render:
            from render import render as export

            export(staging, ["emphasis"], check=True, width_px=1600)
            warnings = proof_warnings(staging / "emphasis.pdf", size, actual)
            if warnings:
                raise ValueError("inspect text and wires: " + " | ".join(warnings[:4]))
        report = dict(
            role="Local symbol-size exception. Standard-size print audit still applies to the master.",
            source_sha256=sha256(data).hexdigest(),
            output_sha256=sha256(file.read_bytes()).hexdigest(),
            group=chosen[0],
            scale=scale,
            page_pt=size,
            center=center,
            rendered=render,
            terminals={
                k: dict(id=w.id, pin=pins[k], far=far) for k, (w, far) in connections.items()
            },
        )
        (staging / "emphasis.json").write_text(json.dumps(report, indent=2) + "\n")
        staging.rename(out)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--group", required=True, help="Name or #ID from focus_device.py --list")
    parser.add_argument("--scale", type=float, required=True)
    parser.add_argument("--width-mm", type=float)
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(emphasize(**vars(args)), indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
