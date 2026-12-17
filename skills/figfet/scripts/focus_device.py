"""Extract an explicitly requested, uniformly enlarged native detail from a FigFET slide."""

import argparse
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from pptx import Presentation
from pptx.util import Pt

from inspect_pptx import inspect, issues
from native_page import read_page
from panels import _drop, _leaves, _regroup
from print_audit import check_geometry, proof_warnings


def groups(shapes, prefix=()):
    for obj in shapes:
        if hasattr(obj, "shapes"):
            path = (*prefix, obj.name)
            yield obj, path
            yield from groups(obj.shapes, path)


def select(slide, names):
    choices = list(groups(slide))
    kept = set()
    chosen = []
    for name in names:
        matches = [
            (obj, path)
            for obj, path in choices
            if (f"#{obj.shape_id}" if name.startswith("#") else obj.name) == name
        ]
        if len(matches) != 1:
            raise ValueError(
                f"choose a unique group for {name!r} using --list and '#ID'"
            )
        obj, path = matches[0]
        kept.update(o.shape_id for o in _leaves(obj.shapes))
        chosen.append(dict(id=obj.shape_id, path=path))
    if not kept:
        raise ValueError("select a nonempty group")
    return kept, chosen


def _terminal_pins(marks, selected):
    """Find the outer anchors of the library MOS, source and capacitor symbols."""
    pins = set()
    plates = set()
    inner = set()
    for m in marks:
        if m.id not in selected:
            continue
        if (m.name, m.kind) in (("Source", "ellipse"), ("Dependent source", "custom")):
            pins.update((m.center[0], y) for y in (m.box[1], m.box[3]))
        elif m.kind != "line":
            continue
        elif m.name == "Gate lead":
            pins.add(m.b)
        elif (
            m.name in ("Drain", "Source") and abs(m.length - 1.2) < 0.002
        ) or m.name == "Source lead":
            pins.add(m.a)
        elif m.name in ("Plate", "Capacitor plate", "Power plate"):
            plates.add(m.center)
        elif m.name == "Capacitor lead":
            # power_cap draws out from the plate, grid_cap draws in from the pin.
            plate, pin = (m.a, m.b) if abs(m.length - 0.6) < 0.002 else (m.b, m.a)
            inner.add(plate)
            pins.add(pin)
    return pins | (plates - inner)


def _wire(m):
    return (
        m.kind == "line"
        and m.name in ("Conductor", "Signal", "Wire", "Supply rail")
        and m.solid
        and m.length > 0
    )


def _terminal_leads(marks, selected, pins):
    """Keep only existing straight lead segments adjacent to selected device terminals."""
    for m in marks:
        if m.id in selected or not _wire(m) or m.name == "Supply rail":
            continue
        if m.a not in pins and m.b not in pins:
            continue
        if m.a in pins and m.b in pins or m.length <= 8:
            yield m
            continue
        p, q = (m.a, m.b) if m.a in pins else (m.b, m.a)
        end = tuple(x + (y - x) * 8 / m.length for x, y in zip(p, q))
        yield replace(m, b=end) if m.a in pins else replace(m, a=end)


def _pin_nets(marks, pins):
    """Trace only explicit endpoints, pins and dots. A bare crossing adds no join."""
    wires = [m for m in marks if _wire(m)]
    points = pins | {m.center for m in marks if m.name == "Junction"}
    points.update(p for m in wires for p in (m.a, m.b))
    adjacent = {p: set() for p in points}
    for m in wires:
        adjacent[m.a].add(m.b)
        adjacent[m.b].add(m.a)
        x, y, u, v = m.box
        if x != u and y != v:
            continue
        for p in points:
            if x <= p[0] <= u and y <= p[1] <= v:
                adjacent[m.a].add(p)
                adjacent[p].add(m.a)

    nets = set()
    reachable = set()
    remaining = set(pins)
    while remaining:
        pending = {remaining.pop()}
        visited = set()
        while pending:
            p = pending.pop()
            visited.add(p)
            pending.update(adjacent[p] - visited)
        reachable.update(visited)
        remaining.difference_update(visited)
        nets.add(frozenset(visited & pins))
    return nets, reachable


def _unrelated_wiring(shapes, chosen, expected, reachable):
    """Trim only additional wire-only context for an isolated MOS selection."""
    if len(chosen) < 2 or not reachable:
        return set()
    context = {item["id"] for item in chosen[1:]}
    original = chosen[0]["id"]
    eligible = set()
    protected = set()
    for obj, _ in groups(shapes):
        if obj.shape_id not in context | {original}:
            continue
        ids = {leaf.shape_id for leaf in _leaves(obj.shapes)}
        if obj.shape_id == original or any(
            not _wire(expected[i]) and expected[i].name != "Junction" for i in ids
        ):
            protected.update(ids)
        else:
            eligible.update(ids)
    # Do not infer terminals for a mixed circuit or trim an explicitly chosen group.
    eligible -= protected
    mos = {"Channel", "Gate", "Gate lead", "Drain", "Source", "Source arrow"}
    if not any(expected[i].name == "Gate lead" for i in protected) or any(
        not expected[i].text and expected[i].name not in mos for i in protected
    ):
        return set()
    return {
        i
        for i in eligible
        if (expected[i].a if _wire(expected[i]) else expected[i].center)
        not in reachable
    }


def _lost_junction(marks, expected):
    """An original dot is still required when at least three arms survive."""
    wires = [m for m in expected.values() if _wire(m)]
    for m in marks:
        if m.id in expected or m.name != "Junction":
            continue
        x, y = m.center
        arms = 0
        for wire in wires:
            a, b, u, v = wire.box
            if (a == u or b == v) and a <= x <= u and b <= y <= v:
                arms += 1 if (x, y) in (wire.a, wire.b) else 2
        if arms >= 3:
            return True
    return False


def _prune(shapes, keep):
    for obj in list(shapes):
        if hasattr(obj, "shapes"):
            _prune(obj.shapes, keep)
            if len(obj.shapes) == 0:
                _drop(obj)
        elif obj.shape_id not in keep:
            _drop(obj)


def _verify(file, expected, page_size, transform, zoom):
    errors = issues(inspect(file), native=True, clean=True)
    _, actual = read_page(file, page_size[0] * 25.4 / 72)
    if set(expected) != {m.id for m in actual}:
        raise ValueError("changed detail membership")
    for m in actual:
        old = expected[m.id]
        if (
            (m.text, m.name, m.groups, m.kind, m.vertices, m.ink, m.fill, m.solid)
            != (
                old.text,
                old.name,
                old.groups,
                old.kind,
                old.vertices,
                old.ink,
                old.fill,
                old.solid,
            )
            or math.dist(m.a, transform(old.a)) > 0.002
            or math.dist(m.b, transform(old.b)) > 0.002
        ):
            errors.append(f"moved or altered native geometry #{m.id}")
        if (
            abs(m.stroke - old.stroke * zoom) > 0.002
            or len(m.runs) != len(old.runs)
            or any(
                abs(new[0] - prev[0] * zoom) > 0.011 or new[1:] != prev[1:]
                for new, prev in zip(m.runs, old.runs)
            )
        ):
            errors.append(f"inconsistent line or text scale #{m.id}")
    if errors:
        raise ValueError(
            "include context or reflow the detail: " + " | ".join(errors[:5])
        )
    return actual


def focus(source, out, group, scale, *, context=(), width_mm=None, render=False):
    """The requested scale applies to the complete detail at its original placed width."""
    if not math.isfinite(scale) or scale <= 1:
        raise ValueError("request one finite enlargement scale greater than one")
    source, out = Path(source), Path(out)
    if out.exists() or out.is_symlink():
        raise ValueError("choose a new detail folder")
    data = source.read_bytes()
    size, marks = read_page(source, width_mm)
    errors = (
        issues(inspect(source), native=True, clean=True)
        + check_geometry(size, marks)[0]
    )
    if errors:
        raise ValueError(
            "check the original at its placement width: " + " | ".join(errors[:4])
        )
    deck = Presentation(BytesIO(data))
    shapes = deck.slides[0].shapes
    # Reject transformed hierarchies before calculating local coordinates.
    list(_leaves(shapes))
    selected, chosen = select(shapes, [group, *context])
    pins = _terminal_pins(marks, selected)
    leads = {m.id: m for m in _terminal_leads(marks, selected, pins)}
    expected = {
        m.id: leads.get(m.id, m) for m in marks if m.id in selected or m.id in leads
    }
    original_nets, _ = _pin_nets(marks, pins)
    kept_nets, reachable = _pin_nets(expected.values(), pins)
    trimmed = _unrelated_wiring(shapes, chosen, expected, reachable)
    if trimmed:
        expected = {i: m for i, m in expected.items() if i not in trimmed}
        kept_nets, _ = _pin_nets(expected.values(), pins)
    if _lost_junction(marks, expected) or original_nets != kept_nets:
        raise ValueError(
            "cropping would lose a junction or change a selected connection. "
            "Include the wiring group with --context or redraw the branch"
        )
    _prune(shapes, expected)
    tree = shapes._spTree
    ids = {n.get("id") for n in tree.xpath(".//p:cNvPr")}
    for anchor in tree.xpath(".//a:stCxn|.//a:endCxn"):
        if anchor.get("id") not in ids:
            raise ValueError(
                "include the group at the other end of the native connector"
            )

    margin = 4 + max(m.stroke for m in expected.values()) * scale / 2
    bounds = [m.box for m in expected.values()]
    left, top = min(x[0] for x in bounds), min(x[1] for x in bounds)
    right, bottom = max(x[2] for x in bounds), max(x[3] for x in bounds)
    # PowerPoint's native page size range starts at one inch.
    page_size = [
        max(72, math.ceil(length * scale + 2 * margin))
        for length in (right - left, bottom - top)
    ]
    if max(page_size) > 4032:
        raise ValueError("detail exceeds PowerPoint page limits")

    def transform(point):
        return tuple(
            total / 2 + (x - mid) * scale
            for total, x, mid in zip(
                page_size, point, ((left + right) / 2, (top + bottom) / 2)
            )
        )

    ratio = scale * size[0] / deck.slide_width.pt
    for obj in _leaves(shapes):
        if obj.rotation:
            raise ValueError("select unrotated device groups")
        m = expected[obj.shape_id]
        x, y, u, v = m.box
        # Round both endpoints in native EMUs so neighboring shapes still meet.
        a, b = (round(t * 12700) for t in transform((x, y)))
        r, d = (round(t * 12700) for t in transform((u, v)))
        obj.left, obj.top = a, b
        obj.width, obj.height = r - a, d - b
        for query, attr in [(".//a:rPr[@sz]", "sz"), ("./p:spPr/a:ln[@w]", "w")]:
            for el in obj._element.xpath(query):
                el.set(attr, str(round(int(el.get(attr)) * ratio)))
    _regroup(shapes)
    deck.slide_width, deck.slide_height = map(Pt, page_size)
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        staging = Path(tmp) / "result"
        staging.mkdir()
        file = staging / "detail.pptx"
        deck.save(file)
        actual = _verify(file, expected, page_size, transform, scale)
        if render:
            from render import render as export

            export(staging, ["detail"], check=True, width_px=1600)
            warnings = proof_warnings(staging / "detail.pdf", page_size, actual)
            if warnings:
                raise ValueError(
                    "inspect text and wires before export: " + " | ".join(warnings[:4])
                )
        result = dict(
            role="Detail only. Review external connections against the master.",
            source_sha256=sha256(data).hexdigest(),
            detail_sha256=sha256(file.read_bytes()).hexdigest(),
            source_width_pt=size[0],
            scale=scale,
            page_pt=page_size,
            groups=chosen,
            omitted_context_wires_and_dots=sorted(trimmed),
            native_marks=len(actual),
            omitted_marks=len(marks) - len(actual),
            retained_leads=[dict(id=m.id, a=m.a, b=m.b) for m in leads.values()],
            rendered=render,
        )
        (staging / "detail.json").write_text(
            json.dumps(result, indent=2) + "\n", encoding="utf-8"
        )
        staging.rename(out)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path, nargs="?")
    p.add_argument("--list", action="store_true")
    p.add_argument("--group")
    p.add_argument("--context", action="append", default=[])
    p.add_argument("--scale", type=float)
    p.add_argument("--width-mm", type=float)
    p.add_argument("--render", action="store_true")
    a = p.parse_args()
    try:
        if a.list:
            for obj, path in groups(Presentation(a.source).slides[0].shapes):
                print(f"#{obj.shape_id}  " + " > ".join(path))
            return
        if not a.group or a.out is None or a.scale is None:
            p.error("provide a new output directory, --group and --scale")
        report = focus(
            a.source,
            a.out,
            a.group,
            a.scale,
            context=a.context,
            width_mm=a.width_mm,
            render=a.render,
        )
        print(json.dumps(report, indent=2))
    except (ValueError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
