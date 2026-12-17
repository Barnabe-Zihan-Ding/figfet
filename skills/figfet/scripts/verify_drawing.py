"""Read back native conductors and check edits against a separate trusted revision."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import tempfile
from zipfile import BadZipFile

from native_page import read_page
from check_wiring import audit, point


EXAMPLES = (
    "pair",
    "sampler",
    "ota",
    "comparator",
    "amplifier",
    "ldo_nodes",
    "mixer",
    "shifter",
    "bandgap",
)


def _segments(spec):
    return Counter(
        tuple(sorted((point(a), point(b))))
        for wire in spec["wires"]
        for a, b in zip(wire, wire[1:])
    )


def extract(marks, spec):
    """Reconstruct only declared scopes. No text or wire color implies connectivity."""
    scale = spec.get("scale", 1)
    if type(scale) is not int or scale < 1:
        raise ValueError("positive integer scale required")

    def grid(pair):
        coords = tuple(round(x * scale) for x in pair)
        if max(abs(c / scale - x) for c, x in zip(coords, pair)) > 0.001:
            raise ValueError(f"off-grid conductor or pin at {pair}")
        return coords

    explicit = any(m.name == "Conductor" and not m.text for m in marks)
    layer = any("Conductors" in m.groups for m in marks)
    segments = []
    dots = []
    errors = []
    observed = defaultdict(list)
    transistors = {k.rsplit(".", 1)[0] for k in spec["pins"] if k.upper().endswith(".G")}
    for m in marks:
        if m.name in ("Gate lead", "Source", "Drain") and m.kind == "line":
            device = next((name for name in reversed(m.groups) if name in transistors), None)
            if device is None and len(transistors) == 1:
                device = next(iter(transistors))
            if device:
                if m.name == "Gate lead":
                    observed[device + ".G"].append(grid(m.b))
                elif abs(m.length - 1.2) < 0.002:
                    observed[device + "." + m.name[0]].append(grid(m.a))
        if m.text or (layer and "Conductors" not in m.groups):
            continue
        if m.name in (("Conductor",) if explicit else ("Wire", "Supply rail")):
            if m.kind != "line" or not m.solid or m.ink in ("", "#FFFFFF"):
                errors.append(f"missing or invalid conductor #{m.id}")
                continue
            segments.append([grid(m.a), grid(m.b)])
        elif m.name == "Junction":
            if m.kind != "ellipse" or m.ink != m.fill or m.fill in ("", "#FFFFFF") or not m.solid:
                errors.append(f"invalid junction #{m.id} at {m.center}")
                continue
            dots.append(grid(m.center))
    if not segments:
        raise ValueError("no supported conductor layer")
    pins = {key: point(pos) for key, pos in spec["pins"].items()}
    for key, old in pins.items():
        if key.rsplit(".", 1)[0] in transistors and key[-2:].upper() in (".G", ".D", ".S"):
            values = observed[key[:-1] + key[-1].upper()]
            if len(values) != 1:
                errors.append(f"{key}: expected one physical anchor, found {len(values)}")
            else:
                pins[key] = values[0]
                if values[0] != old:
                    errors.append(f"{key}: moved pin {old} to {values[0]}")
    for left, right, axis in spec.get("mirrors", []):
        x, y = pins[left]
        if pins[right] != (2 * axis - x, y):
            errors.append(f"broken mirror: {left}, {right} about x={axis}")
    drawing = dict(spec, wires=segments, dots=dots, pins=pins)
    for name, want, got in [
        ("wire", _segments(spec), _segments(drawing)),
        ("dot", Counter(map(point, spec.get("dots", []))), Counter(dots)),
    ]:
        for action, diff in [("missing", want - got), ("extra", got - want)]:
            errors.extend(f"{action} {name} {entry}" for entry in diff.elements())
    return drawing, errors + audit(drawing)


def edits(approved, edited):
    old, new = ({m.id: m for m in page} for page in (approved, edited))
    result = []
    if list(old) != list(new) and old.keys() == new.keys():
        result.append("paint order changed")
    for i in sorted(old.keys() | new.keys()):
        a, b = old.get(i), new.get(i)
        if a is None or b is None:
            result.append(f"#{i}: {'removed' if b is None else 'added'} {(a or b).name}")
        elif a.text != b.text:
            result.append(f"#{i}: label {a.text!r} changed to {b.text!r}")
        elif (a.a, a.b) != (b.a, b.b):
            result.append(f"#{i}: moved {a.text or a.name} from {a.a} to {b.a}")
        elif (a.signature, a.name, a.groups) != (b.signature, b.name, b.groups):
            result.append(f"#{i}: review geometry, formatting or group of {a.text or a.name}")
    return result


def verify(deck, approved, spec):
    if Path(deck).samefile(approved):
        raise ValueError("compare with a separate trusted master")
    errors = audit(spec)
    size, before = read_page(approved)
    _, baseline = extract(before, spec)
    if errors or baseline:
        raise ValueError("invalid master or pin map: " + " | ".join((errors + baseline)[:5]))
    actual, after = read_page(deck)
    drawing, problems = extract(after, spec)
    changes = edits(before, after)
    if actual != size:
        changes.insert(0, "page size changed")
    return dict(
        file=Path(deck).name,
        pins=len(drawing["pins"]),
        nets=len(set(spec["expected"].values())),
        wires=len(drawing["wires"]),
        dots=len(drawing["dots"]),
        mirror_pairs=len(spec.get("mirrors", [])),
        electrical=problems,
        review=changes,
    )


def stock(deck, key):
    from studio import generate

    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / f"{key}.pptx"
        generate(source.parent, [key])
        return verify(
            deck, source, json.loads(source.with_suffix(".json").read_text(encoding="utf-8"))
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("deck", type=Path)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--approved", type=Path)
    g.add_argument("--example", choices=EXAMPLES)
    p.add_argument("--spec", type=Path, help="reviewed JSON accompanying --approved")
    a = p.parse_args()
    if bool(a.spec) != bool(a.approved):
        p.error("supply --approved and --spec together, or use --example alone")
    try:
        result = (
            stock(a.deck, a.example)
            if a.example
            else verify(a.deck, a.approved, json.loads(a.spec.read_text(encoding="utf-8")))
        )
    except (OSError, ValueError, KeyError, TypeError, BadZipFile) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(int(bool(result["electrical"] or result["review"])))
