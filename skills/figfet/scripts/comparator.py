"""Clocked StrongARM comparator with an illustrative, normalized decision sequence.

Device IDs pair left and right. Separate CLK contacts are aliases of one clock.
The timing sketch encodes order and polarity, without any measured time scale.
"""

import math
from check_wiring import audit
from symbols import (
    BLUE,
    INK,
    ORANGE,
    GREY,
    WHITE,
    annotate,
    arrow,
    canvas,
    circle,
    dashed,
    dot,
    fet,
    ground,
    group,
    label,
    line,
    path,
    sub,
)

# (x, y, gate side, PMOS, D, G, S). No inferred nets at unmarked crossings.
DEVICES = {
    1: (107, 167, -1, False, "x", "ip", "tail"),
    2: (179, 167, 1, False, "y", "im", "tail"),
    3: (107, 106, 1, False, "om", "op", "x"),
    4: (179, 106, -1, False, "op", "om", "y"),
    5: (107, 41, 1, True, "om", "op", "dd"),
    6: (179, 41, -1, True, "op", "om", "dd"),
    7: (69, 41, -1, True, "om", "cl", "dd"),
    8: (217, 41, 1, True, "op", "cr", "dd"),
    9: (27, 41, 1, True, "x", "cl", "dd"),
    10: (259, 41, -1, True, "y", "cr", "dd"),
    11: (143, 213, -1, False, "tail", "ct", "gnd"),
}


def comparator_spec():
    pins = {}
    expected = {}

    def pin(name, x, y, net):
        pins[name] = [x, y]
        expected[name] = net

    for i, (x, y, side, p, d, g, s) in DEVICES.items():
        sign = -1 if p else 1
        pin(f"M{i}.D", x, y - sign * 8, d)
        pin(f"M{i}.G", x + 15 * side, y, g)
        pin(f"M{i}.S", x, y + sign * 8, s)
    pin("Supply.L", 22, 16, "dd")
    pin("Supply.R", 264, 16, "dd")
    wires = [[[22, 16], [264, 16]]]
    dots = []

    def link(*pts):
        wires.append(list(map(list, pts)))

    for side in (-1, 1):
        left = side < 0

        def a(d):
            return 143 + side * d

        for d in (36, 74, 116):
            link((a(d), 16), (a(d), 33))
            dots.append([a(d), 16])
        pin("CLK.L" if left else "CLK.R", a(95), 56, "cl" if left else "cr")
        link((a(101), 41), (a(89), 41))
        link((a(95), 41), (a(95), 56))
        dots.append([a(95), 41])
        link((a(116), 49), (a(116), 135), (a(36), 135))
        link((a(36), 114), (a(36), 159))
        dots.append([a(36), 135])
        link((a(36), 49), (a(36), 98))
        link((a(74), 49), (a(74), 74))
        pin("O-" if left else "O+", a(132), 74, "om" if left else "op")
        link((a(132), 74), (a(36), 74))
        dots.extend([[a(74), 74], [a(36), 74]])
        link((a(21), 41), (a(13), 41), (a(13), 106), (a(21), 106))
        level = 83 if left else 64
        link((a(36), level), (a(-13), level))
        dots.extend([[a(36), level], [a(-13), level]])
        pin("IN+" if left else "IN-", a(90), 167, "ip" if left else "im")
        link((a(51), 167), (a(90), 167))
    link((107, 175), (107, 191), (179, 191), (179, 175))
    dots.append([143, 191])
    link((143, 191), (143, 205))
    link((143, 221), (143, 234))
    pin("GND", 143, 234, "gnd")
    pin("CLK.T", 97, 213, "ct")
    link((128, 213), (97, 213))
    spec = dict(pins=pins, expected=expected, dots=dots, wires=wires, rails=wires[:1])
    errors = audit(spec)
    if errors:
        raise ValueError(errors)
    return spec


def _latch(g):
    spec = comparator_spec()
    wires = group(g, "Conductors")
    for chain in spec["wires"]:
        rail = chain in spec["rails"]
        for a, b in zip(chain, chain[1:]):
            line(wires, a, b, INK, 1.45 if rail else 0.75, "Supply rail" if rail else "Wire")
    for x, y in spec["dots"]:
        dot(wires, x, y)
    ground(wires, 143, 234)
    label(wires, 143, 7, sub("V", "DD"))
    for i, (x, y, side, p, *_) in DEVICES.items():
        d = group(g, f"M{i}")
        for name, pos in fet(d, x, y, p, side).items():
            if list(pos) != spec["pins"][f"M{i}.{name}"]:
                raise ValueError("MOS terminal and wiring disagree")
        label(d, x - side * (14 if i >= 10 else 12), y, sub("M", str(i)))

    ports = group(g, "Matched terminals")
    for key in ("CLK.L", "CLK.R", "CLK.T"):
        x, y = spec["pins"][key]
        circle(ports, x, y)
        label(ports, x if key != "CLK.T" else x - 14, y + 8 if key != "CLK.T" else y, "CLK")
    for t, c, j, inname, outname, node in [
        (-1, BLUE, "1", "+", "−", "X"),
        (1, ORANGE, "2", "−", "+", "Y"),
    ]:
        x = 143 + 36 * t
        p = group(g, "Decision branch " + j)
        circle(ports, 143 + t * 90, 167)
        label(ports, 143 + t * 90, 157, sub("V", "IN" + inname))
        circle(ports, 143 + t * 132, 74, color=c)
        label(ports, 143 + t * 131, 64, sub("V", "O" + outname), c)
        label(p, x + 12 * t, 126, sub("V", node), c)
        # Voltage fall indicators sit beside the node. Arrows between
        # latch gates indicate information flow, not gate current.
        annotate(p, (x - 9 * t, 121), (x - 9 * t, 146), "stronger" if t < 0 else "current", c)
        label(p, x - 19 * t, 135, sub("I", j), c)
        h = 83 if t < 0 else 64
        annotate(p, (143 + t * 8, h), (143 - t * 8, h), "signal", c)
    label(ports, 143, 165, sub("I", "1") + sub(" > I", "2"), INK)
    label(ports, 143, 253, sub("(a)  StrongARM latch for V", "IN+") + sub(" > V", "IN−"), size=8.4)


# The two node discharges are piecewise illustrative envelopes. Time 0 is
# the clock edge. Time 1 is the first latch NMOS turn-on in this sketch.
def nodes(t):
    if t <= 0:
        return (1.0, 1.0, 1.0, 1.0)
    if t <= 1:
        return 1 - 0.38 * t, 1 - 0.24 * t, 1.0, 1.0
    z = t - 1
    vx = 0.62 * math.exp(-1.40 * z)
    vy = 0.76 * math.exp(-0.99 * z)
    vm = math.exp(-3.35 * z * z)
    vp = 1 - 0.113 * (z / 0.54) ** 4 * math.exp(4 * (1 - z / 0.54))
    return vx, vy, vm, vp


def _timing(g):
    q = group(g, "Reset and evaluation")
    left, x0, x1, right = 315, 360, 413, 494

    def x(t):
        return x0 + (x1 - x0) * t

    for a, b, title in [(left, x0, "Reset"), (x0, x1, "Discharge"), (x1, right, "Regeneration")]:
        label(q, (a + b) / 2, 9, title)
        annotate(q, (a + 1, 18), (b - 1, 18), "dimension")
    for xx in (x0, x1):
        dashed(q, (xx, 21), (xx, 226), GREY, 0.56)
    label(q, 298, 44, "CLK")
    path(q, [(left, 57), (x0 - 1, 57), (x0 + 1, 31), (right, 31)], INK, 1.1, "Clock")
    for j, (top, bottom) in enumerate([(81, 133), (161, 213)]):
        layer = group(q, "Sense nodes" if not j else "Output nodes")
        label(layer, 298, top, sub("V", "DD"))
        label(layer, 298, bottom, "0", size=7.1)
        line(layer, (left, bottom), (right, bottom), GREY, 0.56, "Ground level")
        dashed(layer, (left, top), (right, top), GREY, 0.42)

        def y(v):
            return bottom - (bottom - top) * v

        def curve(k, start, end, color):
            values = [start + (end - start) * i / 160 for i in range(161)]
            path(layer, [(x(t), y(nodes(t)[k])) for t in values], color, 1.15, "Node voltage")

        start = 0 if not j else 1
        line(layer, (left, top), (x(start), top), INK, 1.08, "Precharge")
        for k, c in [(1, ORANGE), (0, BLUE)]:
            curve(2 * j + k, start, (right - x0) / (x1 - x0), c)
        if not j:
            yy = y(nodes(1)[0])
            dashed(layer, (left, yy), (x1, yy), INK, 0.5)
            label(layer, 337, yy - 7, sub("V", "DD") + sub(" − V", "TN"))
            circle(layer, x1, yy, 1.68, WHITE, BLUE, "First turn-on")
            label(layer, 392, 118, sub("V", "X"), BLUE)
            annotate(layer, (399, 115), (411, yy + 3), "leader", BLUE)
            label(layer, 450, 89, sub("V", "Y"), ORANGE)
            annotate(layer, (444, 91), (428, y(nodes(15 / 53 + 1)[1]) - 2), "leader", ORANGE)
        else:
            label(layer, 481, 177, sub("V", "O+"), ORANGE)
            label(layer, 481, 202, sub("V", "O−"), BLUE)
            mid = x(1 + math.sqrt(math.log(2) / 3.35))
            dashed(layer, (mid, y(0.5)), (mid, 224), INK, 0.55)
            circle(layer, mid, y(0.5), 1.7, WHITE, BLUE, "Half supply")
            dashed(layer, (left, y(0.5)), (mid, y(0.5)), GREY, 0.51)
            label(layer, 332, y(0.5) - 7, sub("V", "DD") + [(" / 2", 0)])
            annotate(layer, (x0, 221), (mid, 221), "dimension")
            label(layer, (x0 + mid) / 2, 230, sub("t", "D"))
            arrow(layer, (455, 230), (right, 230), INK, 0.7, 3.4)
            label(layer, 471, 222, "Time")
    label(q, 394, 253, "(b)  Decision sequence", size=8.4)


def comparator():
    prs, g = canvas(262)
    _latch(g)
    _timing(g)
    return prs
