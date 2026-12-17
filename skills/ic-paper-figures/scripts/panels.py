"""Export individual FigFET panels without rasterizing or flattening shapes.

Inputs are generated 2x working slides. Output slides and PDFs use the
requested physical width at 1:1. Panel letters follow the printed labels,
or reading order for unlettered views. Only FigFET native groups are used.
"""

from copy import deepcopy
from io import BytesIO
from pathlib import Path
import json
import math
import re
import string
from tempfile import TemporaryDirectory
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Pt

from symbols import BLUE, ORANGE, finish_deck, label, unit, sub
from inspect_pptx import inspect, issues

WIDTHS = {"single": 252, "double": 504}
# Multiple native groups can make one view. Retain the closed loop, not just its label.
SETS = {
    "adc_system": [(0,), (1,), (2,), (3,)],
    "comparator": [tuple(range(15)), (15,)],
    "imager": [(0, 1, 2), (3, 4), (5,)],
    "ldo": [(0, 1, 2), (3,)],
    "ldo_nodes": [tuple(range(9))],
    "pll": [tuple(range(6)), (6,)],
    "sar": [(0, 1), (2,), (3,)],
    "mdac": [(0,), (1,), (2,), (3,)],
    "chopper": [(0, 2), (1, 2), (3,), (4,)],
    "scope": [(0,), (1,)],
    "matching": [(0,), (1,), (2,)],
    "losses": [(0,), (1,), (2, 3), (3,)],
}


def catalog(deck, key):
    items = list(deck.slides[0].shapes)
    groups = SETS.get(key) or [(i,) for i, item in enumerate(items) if hasattr(item, "shapes")]
    result = {}
    for i, ids in enumerate(groups):
        if max(ids) >= len(items):
            raise ValueError(f"unexpected top-level layout in {key}")
        name = items[ids[0]].name
        if len(ids) > 1 and key in ("comparator", "imager", "pll", "ldo_nodes"):
            name = {
                ("imager", 0): "Exploded die stack",
                ("imager", 1): "4T pixel and column CDS",
                ("pll", 0): "Complete frequency loop",
                ("comparator", 0): "Complete latch",
                ("ldo_nodes", 0): "Regulator and local responses",
            }[(key, i)]
        result[string.ascii_lowercase[i]] = (ids, re.sub(r"^\([a-z]\)\s*", "", name))
    return result


def _drop(obj):
    node = obj._element
    node.getparent().remove(node)


def _adapt(deck, key, letter):
    """Remove between-panel guides and repeat necessary context locally."""
    items = list(deck.slides[0].shapes)
    if key == "adc_system":
        if letter in ("b", "c", "d"):
            for z in list(items["abcd".index(letter)].shapes)[: 6 if letter == "d" else 1]:
                _drop(z)
        if letter == "d":
            q = items[3].shapes
            label(q, 405, 334, "P (mV)", BLUE)
            label(q, 462, 334, "N (mV)", ORANGE)
    if key == "matching":
        if letter == "a":
            for z in list(items[0].shapes):
                if z.name == "Guide":
                    _drop(z)
        else:
            q = items["abc".index(letter)].shapes
            x = 299 if letter == "b" else 436
            label(
                q,
                x,
                206,
                [("A = ", 0)]
                + sub("C", "F")
                + [(" unit     B = ", 0)]
                + sub("C", "S")
                + [(" unit", 0)],
                size=7.1,
            )
            label(q, x, 218, "D = Dummy", size=7.1)
    if key == "scope":
        q = items["ab".index(letter)].shapes
        x = 135 if letter == "a" else 390
        label(q, x, 227, "R = 100 kΩ     C = 5 pF", size=7.1)
        label(q, x, 239, "Voltage (V)     Current (µA)", size=7.1)
    if key == "losses":
        upper, lower = items[0].shapes, items[1].shapes
        if letter == "a":
            for obj in list(upper):
                if obj.top >= unit(151):
                    _drop(obj)
            for obj in lower:
                if obj.has_text_frame and obj.top > unit(202):
                    copy = deepcopy(obj._element)
                    pos = copy.xpath("./p:spPr/a:xfrm/a:off")[0]
                    pos.set("y", str(int(pos.get("y")) - int(unit(82))))
                    # Reassign globally after copying shared ticks.
                    upper._spTree.append(copy)
            for obj in upper:
                if hasattr(obj, "shapes"):
                    for child in obj.shapes:
                        if child.top > unit(122):
                            child.top += unit(24)
        if letter == "b":
            for obj in list(upper):
                if obj.top >= unit(151):
                    lower._spTree.insert(2, deepcopy(obj._element))
    if key == "mdac" and letter in ("a", "b"):
        x = 126 if letter == "a" else 378
        label(
            items["ab".index(letter)].shapes,
            x,
            158,
            [("Single-ended equivalent     ", 0)] + sub("C", "F") + [(" = ", 0)] + sub("C", "S"),
            size=7.1,
        )


def _leaves(objects):
    for obj in objects:
        if hasattr(obj, "shapes"):
            tr = obj._element.xpath("./p:grpSpPr/a:xfrm")
            if tr:
                tr = tr[0]
                for key, child in [("off", "chOff"), ("ext", "chExt")]:
                    if tr.find(qn("a:" + key)).attrib != tr.find(
                        qn("a:" + child)
                    ).attrib or tr.get("rot"):
                        raise ValueError("Use unscaled, unrotated FigFET groups for extraction")
            yield from _leaves(obj.shapes)
        else:
            yield obj


def _bounds(shapes):
    rects = []
    for obj in shapes:
        w, h = obj.width / 25400, obj.height / 25400
        x, y = obj.left / 25400 + w / 2, obj.top / 25400 + h / 2
        angle = math.radians(obj.rotation)
        a, b = abs(math.cos(angle)), abs(math.sin(angle))
        rx, ry = (a * w + b * h) / 2, (a * h + b * w) / 2
        rects.append((x - rx, y - ry, x + rx, y + ry))
    return (
        min(r[0] for r in rects),
        min(r[1] for r in rects),
        max(r[2] for r in rects),
        max(r[3] for r in rects),
    )


def _regroup(objects):
    for obj in objects:
        if hasattr(obj, "shapes"):
            _regroup(obj.shapes)
            obj._element.recalculate_extents()


def isolate(deck, key, letter, columns="single", keep_letter=False, indices=None):
    """Change a disposable native deck into one panel, retaining all editable leaves."""
    if len(deck.slides) != 1 or columns not in WIDTHS:
        raise ValueError("provide one FigFET slide and a single or double column width")
    objects = deck.slides[0].shapes
    tree = objects._spTree
    if tree.xpath(".//p:pic | .//p:graphicFrame | .//a:blip | .//p:oleObj"):
        raise ValueError("use a native shape-only FigFET drawing")
    if indices is None:
        ids = catalog(deck, key)[letter][0]
        _adapt(deck, key, letter)
    else:
        ids = indices
        if not ids or any(i < 0 or i >= len(objects) for i in ids):
            raise ValueError("select existing top-level groups")
    for i, shape in enumerate(list(objects)):
        if i not in ids:
            _drop(shape)
    leaves = list(_leaves(objects))
    if not leaves:
        raise ValueError("empty panel")
    if not keep_letter:
        for shape in leaves:
            for t in shape._element.xpath(".//a:t"):
                if t.text:
                    t.text = re.sub(r"^\(" + letter + r"\)\s*", "", t.text)
    x0, y0, x1, y1 = _bounds(leaves)
    width = WIDTHS[columns]
    k = min((width - 9) / max(x1 - x0, 1), 685 / max(y1 - y0, 1))
    height = max(72, math.ceil((y1 - y0) * k + 10))
    dx = (width - k * (x0 + x1)) / 2
    dy = (height - k * (y0 + y1)) / 2
    for obj in leaves:
        obj.left = round((obj.left / 25400 * k + dx) * 12700)
        obj.top = round((obj.top / 25400 * k + dy) * 12700)
        obj.width = round(obj.width * k / 2)
        obj.height = round(obj.height * k / 2)
        for prop in obj._element.xpath(".//a:rPr[@sz]"):
            size = int(prop.get("sz")) / 200
            final = min(
                12.0 if size < 8 else 13.0, max(size * k, min(6.9, max(6.55, size * k * 1.10)))
            )
            prop.set("sz", str(round(final * 100)))
        for ln in obj._element.xpath("./p:spPr/a:ln[@w]"):
            ln.set("w", str(round(int(ln.get("w")) * min(1.7, max(k, 0.74)) / 2)))
    _regroup(objects)
    # Remap shape IDs and connector references as one set, after moving shared items.
    lookup = {}
    for n, z in enumerate(tree.xpath(".//p:cNvPr"), 1):
        lookup[z.get("id")] = str(n)
        z.set("id", str(n))
    for anchor in tree.xpath(".//a:stCxn|.//a:endCxn"):
        if anchor.get("id") not in lookup:
            raise ValueError("connector refers to an omitted shape")
        anchor.set("id", lookup[anchor.get("id")])
    deck.slide_width = Pt(width)
    deck.slide_height = Pt(height)
    return finish_deck(deck)


def export_panels(
    source, folder, key, selection, columns, *, proofs=False, keep_letter=False, stock=False
):
    """Extract named views from an unedited FigFET build. Never overwrite originals."""
    data = Path(source).read_bytes()
    catalogued = catalog(Presentation(BytesIO(data)), key)
    if selection == "list":
        for a, (_, name) in catalogued.items():
            print(a + "  " + name)
        return []
    ids = (
        list(catalogued)
        if selection == "all"
        else list(dict.fromkeys(s.strip().lower().strip("()") for s in selection.split(",")))
    )
    if any(s not in catalogued for s in ids):
        raise ValueError("Choose from panels " + ", ".join(catalogued))
    sizes = tuple(WIDTHS) if columns == "both" else (columns,)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    result = []
    with TemporaryDirectory(dir=folder) as tmp:
        dest = Path(tmp)
        for a in ids:
            for col in sizes:
                name = f"{key}_{a}_{col}"
                from compact_views import build_compact

                alternate = build_compact(key, a) if stock and col == "single" else None
                if alternate is None:
                    deck = isolate(Presentation(BytesIO(data)), key, a, col, keep_letter)
                else:
                    deck = isolate(
                        alternate,
                        key,
                        a,
                        col,
                        keep_letter,
                        tuple(range(len(alternate.slides[0].shapes))),
                    )
                path = dest / (name + ".pptx")
                deck.save(path)
                report = inspect(path)
                bad = issues(report, True, True)
                if bad:
                    raise ValueError(name + " " + str(bad))
                sizes_pt = report["slides"][0]["explicit_run_pt"]
                check = min(sizes_pt) < 6.5
                result.append(
                    dict(
                        file=path.name,
                        panel=a,
                        view=catalogued[a][1],
                        columns=col,
                        width_mm=report["width_mm"],
                        min_pt=min(sizes_pt),
                        needs_reflow=check,
                    )
                )
                if check:
                    print(name + " has small type. Reflow before publication.")
        if proofs:
            from render import render

            for i in range(0, len(result), 12):
                render(
                    dest,
                    [Path(x["file"]).stem for x in result[i : i + 12]],
                    proof_px=880,
                    check=True,
                )
        (
            dest
            / (
                key
                + "_"
                + ("-".join(ids) if selection != "all" else "all")
                + "_"
                + columns
                + ".json"
            )
        ).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        for path in dest.iterdir():
            if (folder / path.name).exists() or (folder / path.name).is_symlink():
                raise ValueError("choose a fresh output location for " + path.name)
        for path in list(dest.iterdir()):
            path.replace(folder / path.name)
    return result


def from_builder(key, folder, selection, columns, proofs, keep_letter):
    from studio import generate

    with TemporaryDirectory() as tmp:
        generate(Path(tmp), [key])
        return export_panels(
            Path(tmp) / (key + ".pptx"),
            folder,
            key,
            selection,
            columns,
            proofs=proofs,
            keep_letter=keep_letter,
            stock=True,
        )
