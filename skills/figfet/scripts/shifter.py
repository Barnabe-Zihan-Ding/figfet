"""Dual-supply level shifter and independently sampled ngspice edges.

The stimulus drives M6 directly and M5 through M1/M2. A rising edge
discharges X, turns on M3, raises Y and releases M4. A falling edge
requires B to rise before M5 can discharge Y. The buffered output is
noninverting. Only CL is drawn. CB=6 fF and CX=CY=8 fF are lumped node
loads. Bodies follow the respective rails. This LEVEL=1 teaching example
does not model process-specific voltage tolerance or parasitic extraction.
See shifter.cir and sample_shifter.py for the exact simulation conditions.
"""

import json
from pathlib import Path

from routing import mirror_path, route_path
from plot_grid import draw_grid, reserve
from symbols import (
    BLUE,
    INK,
    RED,
    WHITE,
    annotate,
    canvas,
    cap,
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
    rgb,
)

DATA = json.loads(Path(__file__).with_name("shifter_samples.json").read_text(encoding="utf-8"))

# Transcribed D/G/S terminals. Each ground glyph terminates a separate
# drawing island, tied to node 0 in the deck. VDDH is continuous.
DGS = {
    "M1": ("B", "IN", "L"),
    "M2": ("B", "IN", "G2"),
    "M3": ("Y", "X", "H"),
    "M4": ("X", "Y", "H"),
    "M5": ("Y", "B", "G5"),
    "M6": ("X", "IN", "G6"),
    "M7": ("OUT", "X", "H"),
    "M8": ("OUT", "X", "G8"),
}


def _schematic(root):
    title = "Dual-supply level shifter"
    g = group(root, "(a) " + title)
    label(g, 130, 8, "(a)  " + title, size=8.4)
    pins = {}
    wires = []
    dots = []
    expected = {
        f"{m}.{terminal}": net for m, nets in DGS.items() for terminal, net in zip("DGS", nets)
    }
    expected.update({s: s for s in ["IN", "OUT", "G2", "G5", "G6", "G8", "GL"]})
    expected.update(
        {"CL.1": "OUT", "CL.2": "GL", "VL.1": "L", "VL.2": "L", "VH.1": "H", "VH.2": "H"}
    )
    for number, x, y, side in [
        (1, 44, 54, -1),
        (2, 44, 119, -1),
        (3, 95, 54, 1),
        (4, 165, 54, -1),
        (5, 95, 119, -1),
        (6, 165, 119, 1),
        (7, 223, 54, -1),
        (8, 223, 119, -1),
    ]:
        name = f"M{number}"
        dev = group(g, name)
        anchors = fet(dev, x, y, number in (1, 3, 4, 7), side)
        pins.update({f"{name}.{k}": v for k, v in anchors.items()})
        label(dev, x - 10 * side, y, sub("M", str(number)))
    w = group(g, "Wiring")

    def wire(*points, rail=False):
        wires.append(points)
        for a, b in zip(points, points[1:]):
            line(w, a, b, INK, 1.45 if rail else 0.75, "Conductor")

    for prefix, a, b, txt, voltage in (
        ("VL", 38, 50, "DDL", "0.9"),
        ("VH", 89, 229, "DDH", "1.8"),
    ):
        pins[prefix + ".1"] = (a, 31)
        pins[prefix + ".2"] = (b, 31)
        wire((a, 31), (b, 31), rail=True)
        label(g, (a + b) / 2, 22, [*sub("V", txt), (f" = {voltage} V", False)])
    for x, pm, nm in ((44, 1, 2), (95, 3, 5), (165, 4, 6), (223, 7, 8)):
        wire((x, 31), pins[f"M{pm}.S"])
        dots.append((x, 31))
        wire(pins[f"M{pm}.D"], pins[f"M{nm}.D"])
        pins[f"G{nm}"] = (x, 138)
        wire(pins[f"M{nm}.S"], (x, 138))
        ground(g, x, 138)
    # Both inverter inputs have a full gate extension on each device.
    for x, pm, nm in ((21, 1, 2), (200, 7, 8)):
        wire(pins[f"M{pm}.G"], (x, 54), (x, 119), pins[f"M{nm}.G"])
        dots.append((x, 80))
    wire((165, 80), (200, 80))
    dots.append((165, 80))
    wire((44, 80), (69, 80), (69, 119), pins["M5.G"])
    dots.append((44, 80))
    pins.update(
        {"IN": (5, 80), "OUT": (256, 80), "CL.1": (244, 102), "CL.2": (244, 108), "GL": (244, 138)}
    )
    wire((5, 80), (21, 80))
    wire((223, 80), (256, 80))
    dots.extend([(223, 80), (244, 80)])
    wire((244, 80), (244, 102))
    cap(g, 244, 105)
    wire((244, 108), (244, 138))
    ground(g, 244, 138)
    label(g, 255, 105, sub("C", "L"))
    # Keep the direct input underneath the four devices and ground symbols.
    bypass = route_path(
        (21, 119),
        pins["M6.G"],
        boxes=[(33, 112, 171, 145)],
        clearance=9,
        via=[(190, 154), (190, 119)],
        bounds=(3, 110, 199, 158),
    )
    wire(*bypass)
    dots.append((21, 119))
    # Staggered return wires cross exactly once, with no junction or hump.
    stem = [pins["M3.G"], (118, 54)]
    wire(*stem, (118, 86), (165, 86))
    wire(*mirror_path(stem, 130), (142, 71), (95, 71))
    dots.extend([(165, 86), (95, 71)])
    for p in dots:
        dot(w, *p)
    for port in ("IN", "OUT"):
        circle(w, *pins[port])
    # Snapshots of the first edge use the same data as panel (b).
    for name, x, y, color in [
        ("IN", 11, 70, RED),
        ("B", 56, 70, BLUE),
        ("Y", 108, 97, RED),
        ("X", 152, 97, BLUE),
        ("OUT", 247, 70, RED),
    ]:
        label(g, x, y, sub("V", name), color)
        top = 0.9 if name in ("IN", "B") else 1.8
        t = DATA["crossings_ps"][name][0]
        # Clip with interpolation at the two ends for a consistent window.
        pts = _slice(name, t - 100, t + 100)
        cy = 58 if name == "OUT" else y + (21 if y == 70 else 10)
        path(
            g,
            [(x + (ts - t) * 0.065, cy + 3.3 - 6.6 * v / top) for ts, v in pts],
            color,
            0.95,
            "Edge / " + name,
        )
    mirrors = [[f"M{i}.{p}", f"M{i + 1}.{p}", 130] for i in (3, 5) for p in "DGS"]
    return dict(pins=pins, expected=expected, wires=wires, dots=dots, mirrors=mirrors)


def _slice(name, start, end):
    trace = DATA["waveforms"][name]

    def at(t):
        for (x, u), (y, v) in zip(trace, trace[1:]):
            if x <= t <= y:
                return u + (v - u) * (t - x) / (y - x)
        raise ValueError("Requested time outside simulated interval")

    return [(start, at(start)), *((t, v) for t, v in trace if start < t < end), (end, at(end))]


def _frame(g, a, b, c, d):
    path(g, [(a, b), (c, b), (c, d), (a, d), (a, b)], INK, 0.96, "Axes")


def _transient(root):
    g = group(root, "(b) Simulated node voltages")
    label(g, 382, 8, "(b)  Simulated node voltages", size=8.4)

    def x(t):
        return 297 + t / 1600 * 197

    label(g, 268, 83, "Voltage (V)").rotation = 270
    for i, (high, names) in enumerate(((0.9, ("IN", "B")), (1.8, ("Y", "X")), (1.8, ("OUT",)))):
        band = group(g, "Traces / " + ", ".join(names))
        top = 21 + 44 * i

        def y(v):
            return top + 32 - 27 * v / high

        draw_grid(band,(x(0),top,x(1600),top+37),[x(t) for t in range(0,1601,400)],[y(0),y(high)],transient=True)
        reserve(band, x(505), top + 13, 19)
        if len(names) == 2:
            reserve(band, x(940), top + 24, 15)
        else:
            reserve(band, x(1000), 132, 40)
        for level in (0, high):
            label(band, 286, y(level), f"{level:g}", size=7.1)
        _frame(band, x(0), top, x(1600), top + 37)
        for j, key in enumerate(names):
            color = (RED, BLUE)[j]
            path(
                band,
                [(x(t), y(v)) for t, v in _slice(key, 0, 1600)],
                color,
                1.05,
                "Transient / " + key,
            )
            label(band, x((505, 940)[j]), top + (13 if j == 0 else 24), sub("V", key), color)
    for t in range(0, 1601, 400):
        label(g, x(t), 155, f"{t / 1000:g}", size=7.1)
    label(g, 395, 167, "Time (ns)")
    label(g, x(1000), 132, [*sub("C", "L"), (" = 20 fF", False)])


def _detail(root):
    g = group(root, "(c) Falling-edge delay")
    label(g, 130, 184, "(c)  Falling-edge delay", size=8.4)

    def x(t):
        return 40 + (t - 1000) / 500 * 210

    def y(v):
        return 280 - 73 * v / 1.8

    draw_grid(g,(40,197,250,312),[x(t) for t in range(1000,1501,100)],[y(v) for v in (0,0.45,0.9,1.35,1.8)],transient=True)
    for t in range(1000, 1501, 100):
        label(g, x(t), 321, f"{t / 1000:.1f}", size=7.1)
    for tick in (0, 0.45, 0.9, 1.35, 1.8):
        yt = y(tick)
        label(g, 28, yt, f"{tick:g}", size=7.1)
        if tick in (0.45, 0.9):
            dashed(g, (40, yt), (250, yt))

    for ty in (216, 235):
        reserve(g, x(1050), ty, 19)
    reserve(g, x(1450), 216, 38)
    a, b = (DATA["crossings_ps"][k][1] for k in ("IN", "OUT"))
    reserve(g, x((a + b) / 2), 289, 56)
    _frame(g, 40, 197, 250, 312)
    label(g, 9, 254, "Voltage (V)").rotation = 270
    label(g, 145, 333, "Time (ns)")
    for key, color, tx, ty in [("IN", INK, 1050, 235), ("OUT", RED, 1050, 216)]:
        path(
            g, [(x(t), y(v)) for t, v in _slice(key, 1000, 1500)], color, 1.05, "Voltage / " + key
        )
        label(g, x(tx), ty, sub("V", key), color)
    for t, threshold, c in ((a, 0.45, INK), (b, 0.9, RED)):
        dashed(g, (x(t), y(threshold)), (x(t), 303))
        circle(g, x(t), y(threshold), 1.9, WHITE, c, "Half swing")
    annotate(g, (x(a), 299), (x(b), 299), "dimension")
    label(g, x((a + b) / 2), 289, [*sub("t", "PHL"), (f" = {b - a:.1f} ps", False)])
    label(g, x(1450), 216, [*sub("C", "L"), (" = 20 fF", False)])


def _sweep(root):
    g = group(root, "(d) Load dependence")
    label(g, 382, 184, "(d)  Propagation delay versus load", size=8.4)

    def x(load):
        return 297 + 197 * load / 80

    def y(t):
        return 312 - 115 * t / 300

    draw_grid(g,(297,197,494,312),[x(t) for t in range(0,81,20)],[y(t) for t in range(0,301,50)])
    for load in range(0, 81, 20):
        label(g, x(load), 321, str(load), size=7.1)
    for t in range(0, 301, 50):
        label(g, 285, y(t), str(t), size=7.1)
    label(g, 268, 254, "Propagation delay (ps)").rotation = 270
    label(g, 395, 333, [("Load capacitance ", False), *sub("C", "L"), (" (fF)", False)])
    _frame(g, 297, 197, 494, 312)
    dashed(g, (x(20), 197), (x(20), 312))
    for index, c, name in ((1, BLUE, "PLH"), (2, RED, "PHL")):
        pts = [(x(row[0]), y(row[index])) for row in DATA["delay_ps"]]
        path(g, pts, c, 1, "Delay / " + name)
        for i, (u, v) in enumerate(pts):
            fill = c if i == 2 else WHITE
            r = 2.55 if i == 2 else 1.9
            if index == 2:
                circle(g, u, v, r, fill, c, "Measured crossing")
            else:
                path(
                    g,
                    [(u, v - r), (u + r, v), (u, v + r), (u - r, v)],
                    fill,
                    0.3,
                    "Marker fill",
                    True,
                )
                path(
                    g,
                    [(u, v - r), (u + r, v), (u, v + r), (u - r, v), (u, v - r)],
                    c,
                    0.85,
                    "Measured crossing",
                )
        t = DATA["delay_ps"][2][index]
        tag = label(g, 382, y(t) - 21, [*sub("t", name), (f" = {t:.1f} ps", False)], c, width=56)
        tag.fill.solid()
        tag.fill.fore_color.rgb = rgb(WHITE)
        annotate(g, (357, y(t) - 15), (x(20) + 1.5, y(t) - 3.5), "leader", c)


def shifter():
    deck, root = canvas(342)
    spec = _schematic(root)
    _transient(root)
    _detail(root)
    _sweep(root)
    return deck, spec
