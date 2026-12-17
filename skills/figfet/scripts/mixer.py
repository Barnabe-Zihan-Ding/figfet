"""Double-balanced Gilbert mixer. All traces use mixer.cir, a Level 1 example.

NMOS bulk terminals go to ground. Displayed time is relative to 100 ns.
Panel (b) shows gate voltages and left-branch drain currents. Panel (c)
overlays the first Fourier component of the differential output, without
inserting a fictitious output filter. Panel (d) uses the 1st through 65th
bins of a 4000-point rectangular record sampled at 40 GHz. Markers are
single-sided peak voltages relative to the incident differential RF peak.
"""

import json
import math
from pathlib import Path

from check_wiring import audit
from routing import mirror_path, route_path, place_label, place_pair
from symbols import (
    BLUE,
    RED,
    INK,
    WHITE,
    GRID,
    GREY,
    annotate,
    canvas,
    circle,
    dashed,
    dot,
    fet,
    group,
    ground,
    label,
    line,
    path,
    resistor,
    source,
    sub,
)


def _drawing(g):
    # Independent of placement and routing. Letter case follows mixer.cir.
    nets = {
        "dd": "VDD.L VDD.R R1.H R2.H",
        "on": "OUT- R1.L M3.D M5.D",
        "op": "OUT+ R2.L M4.D M6.D",
        "lop": "LO+.L LO+.R M3.G M6.G",
        "lon": "LO- M4.G M5.G",
        "x": "M3.S M4.S M1.D",
        "y": "M5.S M6.S M2.D",
        "rfp": "RF+ M1.G",
        "rfn": "RF- M2.G",
        "tail": "M1.S M2.S I0.H",
        "0": "I0.L GND",
    }
    expected = {pin: net for net, pins in nets.items() for pin in pins.split()}
    pins = {
        "VDD.L": [36, 31],
        "VDD.R": [216, 31],
        "OUT-": [8, 68],
        "OUT+": [244, 68],
        "LO+.L": [8, 99],
        "LO+.R": [244, 99],
        "LO-": [126, 109],
        "RF+": [8, 145],
        "RF-": [244, 145],
        "I0.H": [126, 167],
        "I0.L": [126, 187],
        "GND": [126, 193],
    }
    mirrors = [["OUT-", "OUT+", 126], ["RF+", "RF-", 126], ["LO+.L", "LO+.R", 126]]
    for i, j, x, y, side in [(1, 2, 69, 145, -1), (3, 6, 42, 99, -1), (4, 5, 96, 99, 1)]:
        pair = place_pair(126, y, [2 * (126 - x)], size=(36, 23), bounds=(8, 81, 244, 158))
        for (k, s), (xx, _) in zip(((i, side), (j, -side)), pair):
            xx = int(xx)
            dev = group(g, f"M{k}")
            anchor = fet(dev, xx, y, side=s)
            pins.update({f"M{k}.{key}": list(pt) for key, pt in anchor.items()})
            label(dev, xx - s * 12, y + (7 if k > 2 else 0), sub("M", str(k)))
        mirrors.extend([[f"M{i}.{p}", f"M{j}.{p}", 126] for p in "DGS"])
    for i, x in enumerate([42, 210], 1):
        pins[f"R{i}.H"], pins[f"R{i}.L"] = [x, 36], [x, 62]
        resistor(g, x, 49)
        label(g, x + (-13 if i == 1 else 13), 49, sub("R", str(i)))
    source(g, 126, 177)
    ground(g, 126, 193)
    # One common positive LO. The two RF drain tracks cross it without dots.
    lo = route_path(
        (20, 99), (232, 99), boxes=[(24, 64, 228, 122)], clearance=4, bounds=(8, 64, 244, 131)
    )
    rail = [[36, 31], [216, 31]]
    wires = [
        rail,
        lo,
        [(8, 68), (156, 68), (156, 91)],
        [(96, 91), (96, 78), (210, 78)],
        [(210, 68), (244, 68)],
        [(111, 99), (141, 99)],
        [(126, 99), (126, 109)],
        [(69, 153), (69, 160), (183, 160), (183, 153)],
        [(126, 160), (126, 167)],
        [(126, 187), (126, 193)],
    ]
    for points in [
        [(42, 31), (42, 36)],
        [(42, 62), (42, 91)],
        [(8, 99), (27, 99)],
        [(42, 107), (42, 117), (96, 117), (96, 107)],
        [(69, 117), (69, 137)],
        [(8, 145), (54, 145)],
    ]:
        wires.extend((points, mirror_path(points, 126)))
    dots = [
        [42, 31],
        [210, 31],
        [42, 68],
        [210, 68],
        [210, 78],
        [126, 99],
        [20, 99],
        [232, 99],
        [69, 117],
        [183, 117],
        [126, 160],
    ]
    spec = dict(
        expected=expected,
        pins=pins,
        wires=[[list(p) for p in w] for w in wires],
        dots=dots,
        rails=[rail],
        mirrors=mirrors,
    )
    errors = audit(spec)
    if errors:
        raise ValueError(errors)
    layer = group(g, "Conductors")
    for w in wires:
        for a, b in zip(w, w[1:]):
            line(layer, a, b, INK, 1.45 if w == rail else 0.75, "Conductor")
    for x, y in dots:
        dot(layer, x, y)
    for pin, x, y, tag, c in [
        ("OUT-", 17, 58, "O−", INK),
        ("OUT+", 235, 58, "O+", INK),
        ("LO+.L", 15, 89, "LO+", RED),
        ("LO+.R", 237, 89, "LO+", RED),
        ("LO-", 126, 118, "LO−", BLUE),
        ("RF+", 19, 135, "RF+", INK),
        ("RF-", 233, 135, "RF−", INK),
    ]:
        circle(g, *pins[pin])
        label(g, x, y, sub("v", tag), c)
    label(g, 126, 22, sub("V", "DD") + [(" = 1.8 V", False)])
    label(g, 126, 47, sub("R", "1") + sub(" = R", "2") + [(" = 4 kΩ", False)])
    label(g, 163, 177, sub("I", "0") + [(" = 200 µA", False)])
    for x, c in [(54, RED), (84, BLUE), (168, BLUE), (198, RED)]:
        annotate(g, (x, 85), (x, 98), "current", c)
    return spec


def _axes(g, rect, xs, ys, xname, yname):
    x, y, r, b = rect
    for u, t in xs:
        if x < u < r:
            line(g, (u, y), (u, b), GRID, 0.42, "Vertical grid")
        if xname:
            label(g, u, b + 9, str(t), size=7.1)
    for v, t in ys:
        if y < v < b:
            line(g, (x, v), (r, v), GRID, 0.42, "Horizontal grid")
        label(g, x - 12, v, str(t).replace("-", "−"), size=7.1)
    path(g, [(x, y), (r, y), (r, b), (x, b), (x, y)], INK, 0.8, "Frame")
    label(g, x - 30, (y + b) / 2, yname).rotation = 270
    if xname:
        label(g, (x + r) / 2, b + 22, xname)


def _steer(g, data):
    label(g, 380, 8, "(b)  LO drive and current steering", size=8.5)
    for j in range(4):
        i, k, c = (3, 6, RED) if j % 2 == 0 else (4, 5, BLUE)
        label(g, 294 + 50 * j + 25, 23, sub("M", str(i)) + sub(", M", str(k)), c)
    ticks = [(294 + 10 * t, t) for t in range(0, 21, 5)]
    _axes(g, (294, 33, 494, 93), ticks, [(40, 1.5), (63, 1.25), (86, "1.0")], None, "Gate (V)")
    _axes(
        g,
        (294, 97, 494, 175),
        ticks,
        [(168, 0), (143, 50), (118, 100)],
        "Time (ns)",
        "Current (µA)",
    )
    for key, name, color, base, factor in [
        ("lop_v", "Positive LO", RED, 178, 92),
        ("lon_v", "Negative LO", BLUE, 178, 92),
        ("i3_ua", "M3 drain", RED, 168, 0.5),
        ("i4_ua", "M4 drain", BLUE, 168, 0.5),
    ]:
        path(g, [(294 + j, base - factor * v) for j, v in enumerate(data[key])], color, 1.08, name)
    for x, y, base, s, c in [
        (319, 54, "v", "LO+", RED),
        (319, 74, "v", "LO−", BLUE),
        (319, 134, "i", "3", RED),
        (369, 134, "i", "4", BLUE),
    ]:
        label(g, x, y, sub(base, s), c)


def _output(g, data):
    label(g, 126, 212, "(c)  Differential output and IF component", size=8.5)
    label(g, 77, 228, sub("v", "O") + sub(" = v", "O+") + sub(" − v", "O−"), GREY)
    label(g, 184, 228, sub("v", "IF") + [(f" = {data['peak_mv'][0]:.2f} mV peak", False)], BLUE)
    _axes(
        g,
        (38, 239, 244, 351),
        [(38 + 2.06 * t, t) for t in range(0, 101, 20)],
        [(295 - 0.45 * v, v) for v in [-100, -50, 0, 50, 100]],
        "Time (ns)",
        sub("v", "O") + [(" (mV)", False)],
    )
    path(
        g,
        [(38 + 206 * j / 2000, 295 - 0.45 * v) for j, v in enumerate(data["vo_mv"][::2])],
        GREY,
        0.85,
        "Differential output",
    )
    amp = data["peak_mv"][0]
    phase = data["phase_rad"][0]
    path(
        g,
        [
            (38 + 206 * j / 200, 295 - 0.45 * amp * math.cos(math.tau * j / 200 + phase))
            for j in range(201)
        ],
        BLUE,
        1.22,
        "10 MHz component",
    )


def _spectrum(g, data):
    label(g, 380, 212, "(d)  Simulated spectrum (Level 1)", size=8.5)
    label(g, 333, 228, sub("f", "RF") + [(" = 110 MHz", False)])
    label(g, 453, 228, sub("f", "LO") + [(" = 100 MHz", False)])
    _axes(
        g,
        (294, 239, 494, 351),
        [(294 + 200 * t / 650, t) for t in range(0, 601, 100)],
        [(271 - 2 * v, v) for v in range(-40, 11, 10)],
        "Frequency (MHz)",
        "Voltage gain (dB)",
    )
    stems = []
    peaks = {}
    for k, v in enumerate(data["peak_mv"], 1):
        gain = 20 * math.log10(v / data["rf_peak_mv"][0]) if v else -math.inf
        if gain < -40:
            continue
        x, y = 294 + 200 * k / 65, 271 - 2 * gain
        c = BLUE if k == 1 else INK
        peaks[k] = (x, y, gain)
        stems.append(((x, 351), (x, y)))
        line(g, (x, 351), (x, y), c, 1.1, "Mixing product")
        circle(g, x, y, 1.6, WHITE, c, "Spectral line")
    for k, coefficient, op, center in [
        (1, "", "−", (325, 259)),
        (21, "", "+", (385, 259)),
        (19, "3", "−", (320, 298)),
        (41, "3", "+", (448, 259)),
    ]:
        x, y, gain = peaks[k]
        c = BLUE if k == 1 else INK
        u, v = place_label(
            (40, 22),
            [center, (center[0], center[1] + 12)],
            wires=stems,
            bounds=(294, 239, 494, 351),
        )
        if k == 1:
            label(g, u, v - 5, sub("f", "RF") + sub(" − f", "LO"), c)
            label(g, u, v + 15, f"{gain:.2f} dB", c)
        else:
            label(g, u, v - 5, sub(coefficient + "f", "LO") + sub(" " + op + " f", "RF"))
        label(g, u, v + 5, f"{10 * k} MHz", c)
        start = (u + (18 if x > u else -18), v + (-5 if y < v else 5))
        length = math.dist(start, (x, y))
        end = (x + 3 * (start[0] - x) / length, y + 3 * (start[1] - y) / length)
        annotate(g, start, end, "leader", c)


def mixer():
    prs, root = canvas(382)
    data = json.loads(Path(__file__).with_name("mixer_samples.json").read_text(encoding="utf-8"))
    g = group(root, "(a) Double-balanced Gilbert mixer")
    label(g, 126, 8, "(a)  Double-balanced Gilbert mixer", size=8.5)
    spec = _drawing(g)
    for x, sign in [(8, 1), (196, -1)]:
        dashed(g, (x, 165), (x + 48, 165), GRID)
        path(
            g,
            [(x + i, 165 - sign * 7 * math.sin(math.tau * i / 48)) for i in range(49)],
            INK,
            0.94,
            "RF input phase",
        )
    label(
        g,
        58,
        188,
        sub("v", "RF+")
        + sub(" − v", "RF−")
        + [(f" = {data['rf_peak_mv'][0]:.0f} mV peak", False)],
    )
    label(g, 213, 188, sub("f", "RF") + [(" = 110 MHz", False)])
    _steer(group(root, "(b) Current steering"), data)
    _output(group(root, "(c) Time-domain conversion"), data)
    _spectrum(group(root, "(d) Frequency-domain conversion"), data)
    return prs, spec
