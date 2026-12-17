"""Editable publication symbols. Coordinates are final-size points, y down."""

import math
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from artwork_text import check_slide
from draw_examples import (
    INK,
    WHITE,
    BLUE,
    line,
    label,
    path,
    group,
    circle,
    ground,
    resistor,
    down,
    unit,
    rgb,
    stroke,
    sub,
)

from colors import GRID as GRID, GREY, RED as RED, ORANGE as ORANGE


def canvas(height, width=504):
    prs = Presentation()
    prs.slide_width, prs.slide_height = unit(width), unit(height)
    prs.core_properties.author = "FigFET contributors"
    prs.core_properties.comments = ""
    prs.core_properties.last_modified_by = ""
    return prs, prs.slides.add_slide(prs.slide_layouts[6]).shapes


def route(g, points, c=INK, w=0.75, name="Signal"):
    for a, b in zip(points, points[1:]):
        line(g, a, b, c, w, name)


def dot(g, x, y, c=INK):
    circle(g, x, y, 1.25, c, c, "Junction")


def dashed(g, a, b, c=GREY, w=0.55):
    edge = line(g, a, b, c, w, "Guide")
    edge.line.dash_style = MSO_LINE_DASH_STYLE.DASH


# Final-size shaft and head length in points. Larger arrows encode a
# documented current increase only. Geometry and signal polarity are separate.
ARROWS = {
    "leader": (0.62, 3.4),
    "dimension": (0.60, 3.6),
    "flow": (0.80, 4.3),
    "signal": (1.05, 4.6),
    "current": (1.05, 4.6),
    "stronger": (1.65, 5.6),
}


def annotate(g, a, b, role, c=INK):
    """Place a semantic arrow in a dedicated group, independent of wiring."""
    width, head = ARROWS[role]
    if math.dist(a, b) < head * (2.1 if role == "dimension" else 1.25):
        raise ValueError("extend this arrow or move the label outside the interval")
    layer = group(g, "Annotation / " + role)
    arrow(layer, a, b, c, width, head, role == "dimension")


def arrow(g, a, b, c=INK, w=ARROWS["flow"][0], head=ARROWS["flow"][1], both=False):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    u, v = dx / length, dy / length
    for (x, y), d in [(b, 1)] + ([(a, -1)] if both else []):
        x0, y0 = x - d * head * u, y - d * head * v
        path(
            g,
            [
                (x, y),
                (x0 - 0.4 * head * v, y0 + 0.4 * head * u),
                (x0 + 0.4 * head * v, y0 - 0.4 * head * u),
            ],
            c,
            0.24,
            "Arrowhead",
            True,
        )
    line(g, (a[0] + both * u, a[1] + both * v), (b[0] - u, b[1] - v), c, w, "Direction")


def block(g, x, y, w, h, title=None, c=INK, fill=WHITE, size=7.8, dash=False):
    obj = g.add_shape(MSO_SHAPE.RECTANGLE, *map(unit, (x, y, w, h)))
    obj.fill.solid()
    obj.fill.fore_color.rgb = rgb(fill)
    stroke(obj, title if isinstance(title, str) else "Block", c, 0.9)
    if dash:
        obj.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if title:
        label(g, x + w / 2, y + h / 2, title, c, size, w - 1)


def cap(g, x, y, vertical=True, c=INK):
    for d in (-2.6, 2.6):
        a, b = ((x - 5, y + d), (x + 5, y + d)) if vertical else ((x + d, y - 5), (x + d, y + 5))
        line(g, a, b, c, 1.35, "Plate")


def grid_cap(g, x, y, vertical=True, c=INK):
    """Place the catalog plates between integer wire anchors at ±3 pt."""
    cap(g, x, y, vertical, c)
    for sign in (-1, 1):
        a, b = sign * 2.6, sign * 3
        pin = (x, y + b) if vertical else (x + b, y)
        plate = (x, y + a) if vertical else (x + a, y)
        line(g, pin, plate, c, 0.75, "Capacitor lead")


def power_cap(g, x, y, vertical=True, c=INK):
    """Compact implementation capacitor. Keep the standard routing anchors."""
    def p(u,v):
        return (x+u, y+v) if vertical else (x+v, y+u)
    for d in (-1,1):
        line(g,p(-4.5,2*d),p(4.5,2*d),c,1.35,"Power plate")
        line(g,p(0,2*d),p(0,2.6*d),c,0.75,"Capacitor lead")


def coil(g, x, y, c=INK):
    pts = [(x - 16, y)]
    for i in range(-6, 103):
        t = i / 96
        pts.append(
            (x - 10 + 20 * t + 3 * math.sin(8 * math.pi * t), y - 4.3 * math.cos(8 * math.pi * t))
        )
    pts.append((x + 16, y))
    path(g, pts, c, 1.35, "Inductor")


def switch(g, x, y, closed=False, vertical=False, c=INK):
    def p(a, b):
        return (x + b, y + a) if vertical else (x + a, y + b)

    line(g, p(-8, 0), p(8, 0 if closed else -8), c, 1.12, "Switch blade")
    for u in (-8, 8):
        circle(g, *p(u, 0), 1.53, WHITE, c, "Contact")


def amp(g, x, y, side=1, plus_top=True, title=""):
    # x is the input edge. Pins are (x,y±9) and (x+34*side,y).
    path(g, [(x, y - 18), (x + 34 * side, y), (x, y + 18), (x, y - 18)], INK, 1.27, "Amplifier")
    for k in (-1, 1):
        label(g, x + 5 * side, y + 9 * k, "+" if (k < 0) == plus_top else "−", size=8, width=8)
    if title:
        label(g, x + 14 * side, y, title, size=7.1)

    top, bottom = (y - 9, y + 9) if plus_top else (y + 9, y - 9)
    return {"+": (x, top), "-": (x, bottom), "out": (x + side * 34, y)}


def upright_amp(g, x, y, *, plus_right=True, title=""):
    """Rotate the standard amplifier toward the top, keeping text upright."""
    path(
        g,
        [(x - 18, y), (x, y - 34), (x + 18, y), (x - 18, y)],
        INK,
        1.27,
        "Upright amplifier",
    )
    for k in (-1, 1):
        label(g, x + 9 * k, y - 5, "+" if (k > 0) == plus_right else "−", size=8, width=8)
    if title:
        label(g, x, y - 14, title, size=7.1)
    dx = 9 if plus_right else -9
    return {"+": (x + dx, y), "-": (x - dx, y), "out": (x, y - 34)}


def comparator_symbol(g, x, y, side=1, plus_top=True):
    """The step mark separates a comparator from a linear gain stage."""
    pins = amp(g, x, y, side, plus_top)
    route(
        g,
        [(x + side * a, y + b) for a, b in [(8, 3), (12, 3), (12, -3), (16, -3)]],
        name="Decision step",
    )
    return pins


def fet(g, x, y, pmos=False, side=-1, horizontal=False, bulk=False, reverse=False):
    """Return anchors. Reverse reflects the source, drain and arrow together."""
    if side not in (-1, 1):
        raise ValueError("gate side must be -1 or 1")

    def p(dx, dy):
        if reverse:
            dy = -dy
        return (x + dy, y + side * dx) if horizontal else (x + side * dx, y + dy)

    s = -1 if pmos else 1
    line(g, p(10, -10.2), p(10, 10.2), INK, 1.35, "Channel")
    line(g, p(13.5, -6.8), p(13.5, 6.8), INK, 1.35, "Gate")
    line(g, p(13.5, 0), p(15, 0), INK, 0.75, "Gate lead")
    for k in [-1, 1]:
        route(
            g,
            [p(0, k * 8), p(0, k * 6.8), p(10, k * 6.8)],
            INK,
            0.75,
            "Source" if k == s else "Drain",
        )
    lo, hi = (4.7, 10) if pmos else (5.3, 0)
    path(
        g,
        [p(hi, 6.8 * s), p(lo, 6.8 * s - 1.8), p(lo, 6.8 * s + 1.8)],
        INK,
        0.28,
        "Source arrow",
        True,
    )
    pins = {"G": p(15, 0), "S": p(0, 8 * s), "D": p(0, -8 * s)}
    if bulk:
        pins["B"] = p(-5, 0)
        dashed(g, p(10, 0), pins["B"], INK, 0.72)
    return pins


def diode(g, x, y, *, horizontal=False, reverse=False, c=INK):
    """The catalog diode. Reverse the anode, cathode and bar together."""

    def p(u, v):
        if reverse:
            v = -v
        return (x + v, y + u) if horizontal else (x + u, y + v)

    path(g, [p(-6, -5), p(6, -5), p(0, 5), p(-6, -5)], c, 0.95, "Diode")
    line(g, p(-6, 5), p(6, 5), c, 1.2, "Cathode")
    return {"A": p(0, -5), "K": p(0, 5)}


def logic_driver(g, x, y, *, invert=False):
    """The register inverter and the measured power gate driver have distinct roles."""
    name = "Inverter" if invert else "Gate driver"
    w, h, weight = (19, 11, 1.22) if invert else (15, 9, 1.35)
    path(g, [(x, y - h), (x + w, y), (x, y + h), (x, y - h)], INK, weight, name)
    if invert:
        circle(g, x + 21.5, y, 2.5, WHITE, INK, "Output inversion")
    dy = h * (w - 7) / w
    return {
        "in": (x, y),
        "out": (x + (24 if invert else w), y),
        "V+": (x + 7, y - dy),
        "V-": (x + 7, y + dy),
    }


def bjt(g, x, y, pnp=False):
    line(g, (x - 6, y - 11), (x - 6, y + 11), INK, 1.35, "Base")
    line(g, (x - 18, y), (x - 6, y))
    s = -1 if pnp else 1
    line(g, (x - 6, y - s * 4), (x + 7, y - s * 12))
    a, b = (x - 6, y + s * 4), (x + 7, y + s * 12)
    arrow(g, *((b, a) if pnp else (a, b)), head=5.5)
    for k in (-1, 1):
        line(g, (x + 7, y + k * 12), (x + 7, y + k * 18))

    return {"B": (x - 18, y), "C": (x + 7, y - s * 18), "E": (x + 7, y + s * 18)}


def source(g, x, y, controlled=False, voltage=False, *, c=INK):
    """Terminals stay at ±10 pt. The independent current symbol uses Fig. 12 scale."""
    if not controlled and not voltage:
        # Keep the current arrow lighter than the outline and preserve wire anchors.
        for d in (-1, 1):
            line(g, (x, y + d * 10), (x, y + d * 6.75), INK, 0.75, "Source lead")
        ring = circle(g, x, y, 6.75, color=c, name="Current source")
        ring.line.width = unit(1.35)
        line(g, (x, y - 5), (x, y + 0.3), c, 0.75, "Current")
        path(g, [(x - 1.9, y - 0.4), (x + 1.9, y - 0.4), (x, y + 5)],
             c, 0.1, "Direction", True)
        return
    if controlled:
        path(
            g,
            [(x, y - 10), (x + 10, y), (x, y + 10), (x - 10, y), (x, y - 10)],
            c,
            0.84,
            "Dependent source",
        )
    else:
        circle(g, x, y, 10, color=c, name="Source")
    if voltage:
        label(g, x, y - 4, "+", c, size=7)
        label(g, x, y + 4, "−", c, size=7)
    else:
        down(g, x, y - 6.4, 12.8, c)


def tg(g, x, y, controls=True, *, c=INK, vertical=False):
    """Four-terminal CMOS transmission gate. Draw two interlocking triangles.

    A and B are interchangeable data pins. EN (NMOS) takes the high level,
    EN_BAR (PMOS, bubble) the low level to close the switch. Controls=False
    suppresses the default clock names only. Vertical rotates the pins clockwise.
    """

    def point(u, v):
        return (x - v, y + u) if vertical else (x + u, y + v)

    pins = {
        "A": point(-17.6, 0),
        "B": point(17.6, 0),
        "EN": point(0, -21),
        "EN_BAR": point(0, 21),
    }
    # The two sloped edges intersect at (0, ±4.5). Each crossing is part
    # of the glyph, independent of the two signal leads.
    for sign, name in [(1, "TG forward"), (-1, "TG reverse")]:
        base = -4.5 * sign
        tip = point(9 * sign, 0)
        path(g, [tip, point(base, -6.75), point(base, 6.75), tip], c, 1.17, name)
        line(g, tip, pins["B" if sign == 1 else "A"], c, 0.75, "TG data")
    line(g, point(0, -4.5), pins["EN"], c, 0.75, "TG enable")
    line(g, point(0, 8.7), pins["EN_BAR"], c, 0.75, "TG complement")
    circle(g, *point(0, 6.6), 2.1, WHITE, c, "TG inversion")
    if controls:
        for sign in [-1, 1]:
            tx, ty = point(10, 18 * sign) if not vertical else point(-9, 18 * sign)
            label(g, tx, ty, "CK", BLUE, size=7.1)
            if sign == 1:
                line(g, (tx - 5.5, ty - 4.4), (tx + 5.5, ty - 4.4), BLUE, 0.62, "Complement")
    return pins


def tg_devices(g, x, y, controls=True):
    """Complementary pair. Two separate gates, two shared signal ports."""
    for pm, k in [(False, -1), (True, 1)]:
        fet(g, x, y, pm, k, True, reverse=not pm)
        line(g, (x, y + k * 15), (x, y + k * 21))
        if controls:
            label(g, x + 11, y + k * 19, "CK", BLUE, size=7.1)
            if pm:
                line(g, (x + 5.5, y + 14.6), (x + 16.5, y + 14.6), BLUE, 0.62, "Complement")
    for dx in (-8, 8):
        line(g, (x + dx, y), (x + 2.2 * dx, y))
    return {"A": (x - 17.6, y), "B": (x + 17.6, y), "EN": (x, y - 21), "EN_BAR": (x, y + 21)}


def finish_deck(prs):
    """Keep open contacts above their own leads without flattening groups."""
    from pptx.oxml.ns import qn

    for slide in prs.slides:
        check_slide(slide._element)
        parents = [slide.shapes._spTree, *slide.shapes._spTree.iter(qn("p:grpSp"))]
        for parent in parents:
            for obj in list(parent):
                if obj.tag != qn("p:sp"):
                    continue
                name = obj.find(qn("p:nvSpPr")).find(qn("p:cNvPr")).get("name")
                if name in {"Contact", "Port"}:
                    parent.append(obj)
    return prs


def symbol_sheet():
    prs, g = canvas(288)
    rows = [
        ["NMOS", "PMOS", "Body contact", "NMOS switch", "PMOS pass", "Transmission gate"],
        ["Resistor", "Capacitor", "Inductor", "Diode", "NPN", "PNP"],
        [
            "Current source",
            "Voltage source",
            "Controlled I",
            "Controlled V",
            "Amplifier",
            "Comparator",
        ],
        ["Open switch", "Closed switch", "Supply rail", "Junction", "Crossing", "Ground"],
    ]
    for r, names in enumerate(rows):
        y = 28 + 71 * r
        if r:
            line(g, (7, y - 33), (497, y - 33), GRID, 0.5, "Divider")
        for i, title in enumerate(names):
            x = 42 + 84 * i
            q = group(g, title)
            label(q, x, y + 31, title, INK, 7.45, 81)
            if r == 0:
                if i == 5:
                    tg(q, x, y)
                    continue
                horiz = i > 2
                a = x if horiz else x + 5
                b = y + 6 if horiz and i == 3 else y - 6 if horiz else y
                pins = fet(q, a, b, i in [1, 4], 1 if i == 4 else -1, horiz, i == 2)
                for key, (u, v) in pins.items():
                    dx, dy = (0, 0)
                    if key == "G":
                        dx, dy = (0, 7 if i == 4 else -7) if horiz else (-9, 0)
                    elif key == "B":
                        dx = 5
                    elif horiz:
                        dx = -11 if u < x else 11
                    else:
                        dy = -9 if v < y else 9
                    line(q, (u, v), (u + dx, v + dy))
                    label(
                        q,
                        u + dx + (6 if dx > 0 else -6 if dx < 0 else 0),
                        v + dy + (4.8 if dy > 0 else -4.8 if dy < 0 else 0),
                        key,
                        BLUE,
                        6.7,
                    )
            elif r == 1:
                if i >= 4:
                    pins = bjt(q, x, y, i == 5)
                    for tag, (u, v) in pins.items():
                        label(q, u + (-6 if tag == "B" else 6), v, tag, BLUE, size=7.1)
                elif i == 2:
                    coil(q, x, y)
                    for k in [-1, 1]:
                        line(q, (x + 16 * k, y), (x + 24 * k, y))
                else:
                    [resistor, cap, None, diode][i](q, x, y)
                    if i == 3:
                        label(q, x + 8, y - 13, "A", BLUE, size=7.1)
                        label(q, x + 8, y + 13, "K", BLUE, size=7.1)
                    for k in [-1, 1]:
                        line(q, (x, y + k * [13, 2.6, 0, 5][i]), (x, y + k * 19))
            elif r == 2:
                if i < 4:
                    source(q, x, y, i >= 2, i % 2)
                    for k in [-1, 1]:
                        line(q, (x, y + k * 10), (x, y + k * 19))
                else:
                    if i == 4:
                        amp(q, x - 16, y, title="A")
                    else:
                        comparator_symbol(q, x - 16, y)
                    for k in (-1, 1):
                        line(q, (x - 24, y + k * 9), (x - 16, y + k * 9))
                    line(q, (x + 18, y), (x + 26, y))

            else:
                if i < 2:
                    switch(q, x, y, i == 1)
                    for k in [-1, 1]:
                        line(q, (x + k * 8, y), (x + k * 19, y))
                elif i == 2:
                    line(q, (x - 18, y - 6), (x + 18, y - 6), INK, 1.45, "Supply rail")
                    label(q, x, y - 16, sub("V", "DD"))
                    for k in [-1, 1]:
                        line(q, (x + k * 13, y - 6), (x + k * 13, y + 10))
                        dot(q, x + k * 13, y - 6)
                elif i in (3, 4):
                    line(q, (x - 18, y), (x + 18, y))
                    line(q, (x, y - 16), (x, y + 16))
                    if i == 3:
                        dot(q, x, y)
                else:
                    line(q, (x, y - 13), (x, y + 4))
                    ground(q, x, y + 4)
    return prs


# Signal overlays are separate, printable shapes. Never add them to a pin map.
def _round_stroke(obj):
    from pptx.oxml.xmlchemy import OxmlElement

    ln = obj._element.spPr.get_or_add_ln()
    ln.set("cap", "rnd")
    for item in list(ln):
        if item.tag.split("}")[-1] in ("round", "bevel", "miter"):
            ln.remove(item)
    ln.append(OxmlElement("a:round"))
    return obj


def verdict(g, x, y, passed):
    """Native marks avoid platform-specific checkmark or emoji glyphs."""
    from colors import VECTOR

    layer = group(g, "Satisfied" if passed else "Violated")
    if passed:
        pts = [(x - 4.4, y - 0.1), (x - 1.2, y + 3.2), (x + 4.5, y - 3.8)]
        _round_stroke(path(layer, pts, VECTOR["cancellation"], 1.76, "Check"))
    else:
        for side in (1, -1):
            _round_stroke(
                line(
                    layer,
                    (x - 3.75, y - side * 3.75),
                    (x + 3.75, y + side * 3.75),
                    RED,
                    1.76,
                    "Cross",
                )
            )


def shade(g, x, y, w, h, good=False, subtle=False):
    """Add a solid highlight before drawing the circuit or plot over it."""
    from colors import DATA

    col = DATA["annotation"][("active" if good else "risk") + ("_band" if subtle else "")][1:]
    obj = g.add_shape(
        MSO_SHAPE.RECTANGLE if subtle else MSO_SHAPE.ROUNDED_RECTANGLE, *map(unit, (x, y, w, h))
    )
    if not subtle:
        obj.adjustments[0] = min(0.2, 2.5 / min(w, h))
    stroke(obj, "Time interval" if subtle else "Local emphasis", col, 0.01)
    obj.line.fill.background()
    obj.fill.solid()
    obj.fill.fore_color.rgb = rgb(col)
    return obj


def signal_path(g, points, color=BLUE, *, width=1.78, head=5.95, radius=2.65):
    """Rounded information-flow overlay on an orthogonal route at print size."""
    if len(points) < 2 or min(width, head, radius) <= 0:
        raise ValueError("use positive dimensions and at least two anchors")
    units = []
    lengths = []
    for a, b in zip(points, points[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        if (dx == 0) == (dy == 0):
            raise ValueError("use orthogonal nonzero runs")
        n = math.hypot(dx, dy)
        u = (dx / n, dy / n)
        if units and (units[-1][0] == 0) == (u[0] == 0):
            raise ValueError("use one anchor per turn")
        units.append(u)
        lengths.append(n)
    if lengths[-1] < head + (radius if len(points) > 2 else 1):
        raise ValueError("last segment too short for arrowhead")
    layer = group(g, "Signal flow")

    def at(p, u, d):
        return p[0] + d * u[0], p[1] + d * u[1]

    trace = [points[0]]
    for i, p in enumerate(points[1:-1]):
        r = min(radius, 0.45 * lengths[i], 0.45 * lengths[i + 1])
        u, v = units[i : i + 2]
        center = at(at(p, u, -r), v, r)
        for j in range(9):
            t = math.pi * j / 16
            trace.append(at(at(center, u, r * math.sin(t)), v, -r * math.cos(t)))
    u = units[-1]
    normal = (-u[1], u[0])
    tip = points[-1]
    base = at(tip, u, -head)
    trace.append(at(base, u, 0.2))
    _round_stroke(path(layer, trace, color, width, "Signal path"))
    obj = path(
        layer,
        [at(base, normal, -0.495 * head), tip, at(base, normal, 0.495 * head)],
        color,
        0.01,
        "Flow head",
        True,
    )
    obj.line.fill.background()
