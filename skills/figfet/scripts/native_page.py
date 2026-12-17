"""Read the placed geometry of FigFET's unrotated native group hierarchy."""

from dataclasses import dataclass
from hashlib import sha256
import math
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from gate_leads import NS


@dataclass(frozen=True)
class Mark:
    id: int
    name: str
    groups: tuple
    kind: str
    a: tuple
    b: tuple
    stroke: float
    ink: str
    fill: str
    solid: bool
    text: str
    runs: tuple
    signature: str
    vertices: tuple = ()

    @property
    def box(self):
        return (*map(min, self.a, self.b), *map(max, self.a, self.b))

    @property
    def center(self):
        return tuple((u + v) / 2 for u, v in zip(self.a, self.b))

    @property
    def length(self):
        return math.dist(self.a, self.b)


def _color(parent):
    if parent is None:
        return ""
    child = parent.find("a:solidFill/a:srgbClr", NS)
    return "" if child is None else "#" + child.get("val", "").upper()


def _semantic(node):
    # Stable across ZIP timestamps, namespace prefixes, shape IDs and author metadata.
    tag = node.tag.split("}")[-1]
    if tag in ("cNvPr", "extLst", "creationId"):
        return ()
    return (
        tag,
        sorted(node.attrib.items()),
        node.text if tag == "t" else None,
        tuple(filter(bool, map(_semantic, node))),
    )


def _vertices(props, fx, fy, angle):
    """Unit-box vertices for simple library outlines. Ignore data polylines."""
    geom = props.find("a:custGeom/a:pathLst/a:path", NS)
    if geom is None or angle or len(geom) > 6:
        return ()
    try:
        w, h = float(geom.get("w", 0)), float(geom.get("h", 0))
        if w <= 0 or h <= 0:
            return ()
        pts = [
            (float(p.get("x")) / w, float(p.get("y")) / h)
            for p in geom.findall(".//a:pt", NS)
        ]
        return tuple(
            (round(1 - x if fx else x, 5), round(1 - y if fy else y, 5)) for x, y in pts
        )
    except (TypeError, ValueError):
        return ()


def _walk(parent, scale, ox=0, oy=0, sx=1, sy=1, groups=()):
    for node in parent:
        kind = node.tag.split("}")[-1]
        if kind in ("nvGrpSpPr", "grpSpPr", "extLst"):
            continue
        if kind not in ("grpSp", "cxnSp", "sp"):
            raise ValueError(f"unsupported native object {kind}")
        meta = node.find("./*/p:cNvPr", NS)
        name = meta.get("name", "")
        if meta.get("hidden") in ("1", "true"):
            raise ValueError(f"hidden shape {name}")
        group = kind == "grpSp"
        props = node.find("p:grpSpPr" if group else "p:spPr", NS)
        tr = props.find("a:xfrm", NS)
        if tr is None:
            raise ValueError(f"missing transform for {name}")

        def pair(tag, prefix=""):
            elem = tr.find("a:" + tag, NS)
            if elem is None:
                raise ValueError(f"incomplete transform for {name}")
            return [int(elem.get(prefix + i)) for i in "xy"]

        x, y = pair("off")
        w, h = pair("ext", "c")
        fx, fy = [tr.get("flip" + i) in ("1", "true") for i in "HV"]
        angle = int(tr.get("rot", "0")) % 21600000
        if group:
            if any(child.tag != "{" + NS["a"] + "}xfrm" for child in props):
                raise ValueError(
                    f"unsupported group effect or inherited styling on {name}"
                )
            if fx or fy or angle:
                raise ValueError(f"review flipped or rotated group {name}")
            u, v = pair("chOff")
            cw, ch = pair("chExt", "c")
            if (not cw and w) or (not ch and h) or (cw and not w) or (ch and not h):
                raise ValueError(f"degenerate group {name}")
            ax, ay = sx * (w / cw if cw else 1), sy * (h / ch if ch else 1)
            yield from _walk(
                node,
                scale,
                ox + sx * x - ax * u,
                oy + sy * y - ay * v,
                ax,
                ay,
                groups + (name,),
            )
            continue
        line = props.find("a:ln", NS)
        geom = props.find("a:prstGeom", NS)
        typ = geom.get("prst") if geom is not None else "custom"
        if kind == "cxnSp" and (angle or typ not in ("line", "straightConnector1")):
            raise ValueError(f"unsupported connector {name} ({typ}, rotation {angle})")
        a, b = [
            (
                round((ox + sx * (x + i * w)) * scale / 12700, 6),
                round((oy + sy * (y + j * h)) * scale / 12700, 6),
            )
            for i, j in ((fx, fy), (not fx, not fy))
        ]
        if angle:
            r = math.radians(angle / 60000)
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dx = sx * (abs(h * math.sin(r)) + abs(w * math.cos(r))) * scale / 25400
            dy = sy * (abs(w * math.sin(r)) + abs(h * math.cos(r))) * scale / 25400
            a, b = (mx - dx, my - dy), (mx + dx, my + dy)
        width = 0 if line is None else int(line.get("w", "0")) * scale / 12700
        dash = None if line is None else line.find("a:prstDash", NS)
        solid = bool(
            width
            and line.find("a:noFill", NS) is None
            and line.find("a:custDash", NS) is None
            and (dash is None or dash.get("val") == "solid")
        )
        runs = []
        for r in node.findall(".//a:rPr", NS):
            font = r.find("a:latin", NS)
            runs.append(
                (
                    int(r.get("sz", "0")) * scale / 100,
                    int(r.get("baseline", "0")),
                    font.get("typeface") if font is not None else "",
                    r.get("b") in ("1", "true"),
                    r.get("i") in ("1", "true"),
                    _color(r),
                )
            )
        text = "".join(t.text or "" for t in node.findall(".//a:t", NS))
        sig = sha256(repr((_semantic(node), a, b)).encode()).hexdigest()
        yield Mark(
            int(meta.get("id")),
            name,
            groups,
            typ,
            a,
            b,
            width,
            _color(line),
            _color(props),
            solid,
            text,
            tuple(runs),
            sig,
            _vertices(props, fx, fy, angle) if typ == "custom" else (),
        )


def read_page(path, width_mm=None):
    """Return page size in print points and its marks in paint order. One slide only."""
    with ZipFile(Path(path)) as deck:
        info = ET.fromstring(deck.read("ppt/presentation.xml"))
        if len(info.findall("p:sldIdLst/p:sldId", NS)) != 1:
            raise ValueError("expected a single slide")
        size = info.find("p:sldSz", NS)
        w, h = [int(size.get(k)) / 12700 for k in ("cx", "cy")]
        rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        rid = info.find("p:sldIdLst/p:sldId", NS).get("{" + rel + "}id")
        links = ET.fromstring(deck.read("ppt/_rels/presentation.xml.rels"))
        targets = [
            r.get("Target")
            for r in links
            if rid
            and r.get("Id") == rid
            and r.get("Type") == rel + "/slide"
            and r.get("TargetMode", "Internal") == "Internal"
        ]
        if len(targets) != 1 or not re.fullmatch(
            r"(?:/ppt/)?slides/slide[1-9][0-9]*[.]xml", targets[0] or ""
        ):
            raise ValueError("unsupported slide relationship")
        actual = "ppt/" + targets[0].removeprefix("/ppt/")
        parts = [
            n
            for n in deck.namelist()
            if re.fullmatch(r"ppt/slides/slide[0-9]+[.]xml", n)
        ]
        if parts != [actual]:
            raise ValueError("missing, duplicate or unreferenced slide parts")
        slide = ET.fromstring(deck.read(actual))
        if slide.get("show") in ("0", "false"):
            raise ValueError("hidden slide")
    if width_mm is None:
        scale = 0.5 if abs(w - 1008) < 0.01 else 1.0
    else:
        if not math.isfinite(width_mm) or width_mm <= 0:
            raise ValueError("invalid print width")
        scale = width_mm * 72 / 25.4 / w
    marks = list(_walk(slide.find("p:cSld/p:spTree", NS), scale))
    if not marks or len({m.id for m in marks}) != len(marks):
        raise ValueError("empty page or duplicate shape IDs")
    return (round(w * scale, 5), round(h * scale, 5)), marks
