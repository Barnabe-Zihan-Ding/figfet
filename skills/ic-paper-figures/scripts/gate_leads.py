"""Check MOS gate extensions on FigFET drawings with native named lines."""

from xml.etree import ElementTree as ET

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}


def _coord(el, attr):
    return int(el.attrib[attr])


def _wires(root, ox=0, oy=0, sx=1, sy=1):
    """The library generates unrotated groups with independent x and y scaling."""
    for obj in root:
        if obj.tag == ET.QName(NS["p"], "grpSp"):
            tr = obj.find("./p:grpSpPr/a:xfrm", NS)
            if tr is None:
                yield from _wires(obj, ox, oy, sx, sy)
                continue
            offset, extent, start, span = [
                tr.find("a:" + name, NS) for name in ("off", "ext", "chOff", "chExt")
            ]
            if any(v is None for v in (offset, extent, start, span)):
                continue
            ax = sx * _coord(extent, "cx") / max(1, _coord(span, "cx"))
            ay = sy * _coord(extent, "cy") / max(1, _coord(span, "cy"))
            yield from _wires(
                obj,
                ox + sx * _coord(offset, "x") - ax * _coord(start, "x"),
                oy + sy * _coord(offset, "y") - ay * _coord(start, "y"),
                ax,
                ay,
            )
        elif obj.tag == ET.QName(NS["p"], "cxnSp"):
            tr = obj.find("./p:spPr/a:xfrm", NS)
            if tr is None:
                continue
            pos = tr.find("a:off", NS)
            extent = tr.find("a:ext", NS)
            if pos is None or extent is None:
                continue
            x = ox + sx * _coord(pos, "x")
            y = oy + sy * _coord(pos, "y")
            w = sx * _coord(extent, "cx")
            h = sy * _coord(extent, "cy")
            if w and h:
                continue
            stroke = obj.find("./p:spPr/a:ln", NS)
            if stroke is not None:
                dash = stroke.find("a:prstDash", NS)
                if (
                    stroke.find("a:noFill", NS) is not None
                    or stroke.get("w") == "0"
                    or (dash is not None and dash.get("val") != "solid")
                ):
                    continue
            name = obj.find("./p:nvCxnSpPr/p:cNvPr", NS).get("name", "")
            a, b = (x, y), (x + w, y + h)
            if tr.get("flipH") in ("1", "true") or tr.get("flipV") in ("1", "true"):
                a, b = b, a
            yield name, a, b


def check_gates(slide):
    """A gate pin must continue beyond the device. Text and port rings do not count."""
    root = slide.find("p:cSld/p:spTree", NS)
    if root is None:
        return []
    wires = list(_wires(root))
    issues = []
    for name, a, b in wires:
        if name != "Gate lead":
            continue
        axis = 0 if a[0] != b[0] else 1
        lead = abs(b[axis] - a[axis])
        # The intrinsic pin is 1.5 pt. Require a visible conductor at least
        # four times the pin length (6 pt), independent of group scale or placement.
        if any(
            kind not in ("Gate lead", "Gate", "Direction", "Guide", "Divider", "Ground", "Plate")
            and (min(abs(u[0] - b[0]) + abs(u[1] - b[1]), abs(v[0] - b[0]) + abs(v[1] - b[1])) < 5)
            and abs(v[axis] - u[axis]) + 5 >= 4 * lead
            and (b[axis] - a[axis]) * (u[axis] + v[axis] - 2 * b[axis]) > 0
            for kind, u, v in wires
        ):
            continue
        issues.append(
            "missing MOS gate wire at slide coordinates (%.1f, %.1f) pt"
            % (b[0] / 12700, b[1] / 12700)
        )
    return issues
