"""Balanced bandgap core, PTAT construction and open-model DC sweep.

Source for the topology: The Art of Analog IC Design §14.4
https://www.skillsurf.org/art_of_aicd/chapters/14-references/
Independent sizing and drawing. The curves assume infinite servo gain.
Symbols on the curves are DC samples from bandgap.cir (finite gain).
No startup, stability, process, mismatch or loaded-output claims.
"""

import math
from pathlib import Path

from check_wiring import audit
from study_sources import configured, check_value
from sample_bandgap import MARKERS
from routing import route_path, mirror_path
from plot_grid import draw_grid, reserve
from symbols import (
    BLUE,
    INK,
    RED,
    WHITE,
    ORANGE,
    annotate,
    bjt,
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
    resistor,
    sub,
    upright_amp,
)

KQ = 8.617333262e-5
R1, R2 = 5600, 53100


def ptat(t):
    return KQ * (273.15 + t) * math.log(8)


def terms(t, r2=R2):
    """Return V_EB3 and I R2 in volts, given temperature in degrees Celsius."""
    T = 273.15 + t
    T0 = 300.15
    i = ptat(t) / R1
    # PNP emitter current is (1 + 1/BF) times collector current.
    Is = 1e-16 * (T / T0) ** 3 * math.exp((1.11 / KQ) * (1 / T0 - 1 / T))
    return KQ * T * math.log(i / (1.01 * Is)), i * r2


def samples(csv_text=None):
    if csv_text is None:
        csv_text = Path(__file__).with_name("bandgap.csv").read_text(encoding="ascii")
    rows = csv_text.splitlines()
    if not rows or rows[0] != "temp_c,veb3_v,ir2_v":
        raise ValueError("Unexpected bandgap CSV header")
    return [tuple(map(float, row.split(","))) for row in rows[1:]]


def validate(data, r2):
    check_value("bandgap", r2 / 1000)
    if any(len(row) != 3 for row in data) or [row[0] for row in data] != list(MARKERS):
        raise ValueError("Incomplete bandgap marker sweep")
    for t, a, b in data:
        eb, ir = terms(t, r2)
        if not (abs(eb - a) < 2e-6 and abs(ir - b) < 15e-6):
            raise ValueError(
                f"Bandgap samples disagree with R2 at {t:g} °C. Run study_refresh.py"
            )


def _spec():
    nets = {
        "dd": "VDD.L VDD.R M1.S M2.S M3.S",
        "gate": "M1.G M2.G M3.G A1.OUT",
        "x": "M1.D A1.MINUS Q1.E",
        "y": "M2.D A1.PLUS R1.H",
        "ref": "M3.D R2.H REF",
        "e2": "R1.L Q2.E",
        "e3": "R2.L Q3.E",
        "0": "Q1.B Q1.C Q2.B Q2.C Q3.B Q3.C GND",
    }
    pins = {"VDD.L": (35, 18), "VDD.R": (210, 18), "GND": (112, 181), "REF": (236, 95)}
    # Use a continuous, perfectly straight crossing of M2.S in the
    # corridor between the device and the rail. No dot at this crossing.
    tap = route_path(
        (101, 42),
        (190, 42),
        [(111, 32, 146, 52)],
        via=[(179, 42)],
        clearance=5,
        bounds=(85, 23, 195, 51),
    )
    left = route_path((74, 85), (40, 95), [(40, 54, 44, 84)], via=[(74, 95)])
    rail = [(35, 18), (210, 18)]
    wires = [
        rail,
        [(55, 42), (111, 42)],
        tap,
        [(83, 42), (83, 51)],
        left,
        mirror_path(left, 83),
        [(40, 50), (40, 135)],
        [(126, 50), (126, 102)],
        [(205, 50), (205, 102)],
        [(205, 95), (236, 95)],
        [(126, 128), (126, 135)],
        [(205, 128), (205, 135)],
        [(15, 176), (205, 176)],
        [(112, 176), (112, 181)],
    ]
    dots = [(83, 42), (101, 42), (40, 95), (126, 95), (205, 95)]
    for x in (40, 126, 205):
        wires.extend([[(x, 18), (x, 34)], [(x, 171), (x, 176)], [(x - 25, 153), (x - 25, 176)]])
        dots.append((x, 18))
    dots.extend([(40, 176), (101, 176), (112, 176), (126, 176), (180, 176)])
    mirrors = [("M1." + pin, "M2." + pin, 83) for pin in "SDG"] + [("A1.MINUS", "A1.PLUS", 83)]
    return dict(
        expected={k: n for n, s in nets.items() for k in s.split()},
        pins=pins,
        wires=wires,
        dots=dots,
        mirrors=mirrors,
    )


def _core(g, r2):
    s = _spec()

    def attach(name, anchors):
        s["pins"].update({f"{name}.{p}": v for p, v in anchors.items()})

    for n, (x, side) in enumerate([(40, 1), (126, -1), (205, -1)], 1):
        dev = group(g, f"M{n}")
        attach(f"M{n}", fet(dev, x, 42, True, side))
        label(dev, x - side * 13, 42, sub("M", str(n)))
        dev = group(g, f"Q{n}")
        attach(f"Q{n}", bjt(dev, x - 7, 153, pnp=True))
        label(dev, x + 10, 148, sub("Q", str(n)))
        label(dev, x + 10, 159, "8×" if n == 2 else "1×")
        if n != 1:
            dev = group(g, f"R{n - 1}")
            resistor(dev, x, 115)
            attach(f"R{n - 1}", {"H": (x, 102), "L": (x, 128)})
            label(dev, x - (19 if n == 2 else 21), 109, sub("R", str(n - 1)))
            label(dev, x - (19 if n == 2 else 21), 120, f"{(R1 if n == 2 else r2) / 1000:g} kΩ")
    amp = group(g, "A1 / DC error amplifier")
    servo = upright_amp(amp, 83, 85, plus_right=True, title=sub("A", "1"))
    attach("A1", {"OUT": servo["out"], "PLUS": servo["+"], "MINUS": servo["-"]})
    if errors := audit(s):
        raise ValueError(errors)
    wires = group(g, "Conductors")
    for j, wire in enumerate(s["wires"]):
        for a, b in zip(wire, wire[1:]):
            line(wires, a, b, INK, 1.45 if j == 0 else 0.75, "Conductor")
    for loc in s["dots"]:
        dot(wires, *loc)
    ground(wires, *s["pins"]["GND"])
    circle(wires, *s["pins"]["REF"])
    label(g, 122, 8, sub("V", "DD") + [(" = 1.8 V", False)])
    label(g, 225, 87, sub("V", "REF"))
    label(g, 50, 88, sub("V", "X"))
    label(g, 116, 88, sub("V", "Y"))
    ann = group(g, "PTAT current and voltage drops")
    for x, dx in [(32, -8), (134, 8), (197, -8)]:
        annotate(ann, (x, 58), (x, 82), "current", BLUE)
        label(ann, x + dx, 70, "I", BLUE)
    for x, y1, y2, col, txt in [
        (137, 95, 135, BLUE, sub("ΔV", "EB")),
        (224, 95, 135, BLUE, sub("IR", "2")),
        (224, 135, 176, RED, sub("V", "EB3")),
    ]:
        annotate(ann, (x, y1 + 3), (x, y2 - 3), "dimension", col)
        label(ann, x + 14, (y1 + y2) / 2, txt, col)
    label(g, 65, 116, sub("V", "X") + sub(" ≈ V", "Y"))
    label(g, 125, 197, "(a)  First-order bandgap core", size=8.5)
    return s


def _plot_text(g, x, y, text, color=INK, *, width=None):
    # Opaque backgrounds keep the light grid off the small subscript glyphs.
    from draw_examples import rgb

    shape = label(g, x, y, text, color, width=width)
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(WHITE)


def _axes(g, x, y, xt, yt, axis):
    left, r = x(xt[0]), x(xt[-1])
    t, b = y(yt[-1]), y(yt[0])
    if axis == "Temperature (°C)":
        t -= 16

    def tick(v):
        return (f"{v:.1f}" if v > 1000 else f"{v:g}").replace("-", "−")

    draw_grid(g, (left,t,r,b), [x(v) for v in xt], [y(v) for v in yt])
    for v in yt:
        label(g, left - (17 if v > 1000 else 15), y(v), tick(v), size=7)
    for v in xt:
        label(g, x(v), b + 9, tick(v), size=7)
    path(g, [(left, t), (r, t), (r, b), (left, b), (left, t)], INK, 0.96, "Frame")
    label(g, (left + r) / 2, b + 21, axis)


def _balance(g):
    def x(i):
        return 282 + 21 * (i - 5)

    def y(v):
        return 92 - v * 1.50

    label(g, 434, 10, sub("I = V", "T") + sub(" ln 8 / R", "1"))
    _axes(
        g, x, y, [5, 7, 9, 11, 13, 15], [-45, -30, -15, 0, 15, 30, 45], "Branch current, I (µA)"
    )
    label(g, 310, 10, sub("V", "Y") + sub(" − V", "X") + [(" (mV)", False)])
    line(g, (282, 92), (492, 92), INK, 0.72, "Balance")
    reserve(g, 317, 49, 59, 39, legend=True)
    for j, (t, c) in enumerate([(-40, BLUE), (27, INK), (125, ORANGE)]):
        h = 36 + 13 * j
        line(g, (292, h), (308, h), c, 1.2, "Key")
        label(g, 329, h, f"{t} °C".replace("-", "−"), c)
        dv = ptat(t) * 1000
        i = dv * 1000 / R1
        dashed(g, (x(i), 92), (x(i), 159.5), c)
        line(
            g,
            (x(5), y(5 * R1 / 1000 - dv)),
            (x(15), y(15 * R1 / 1000 - dv)),
            c,
            1.18,
            "Differential voltage",
        )
        circle(g, x(i), 92, 2.3, WHITE, c, "Balanced current")
        label(g, x(i) - 2, 83, f"{i:.2f}", c)
    label(g, 380, 197, "(b)  Current at zero input error", size=8.5)


def _range(values):
    # Keep clear margins at both extremes, even for a monotonic sweep.
    vmin = min(values)
    vmax = max(values)
    for step in (0.5, 1, 1.5, 2, 2.5, 3, 4, 5):
        first = step * math.floor(vmin / step - 0.25)
        if first + 5.75 * step >= vmax:
            return [first + j * step for j in range(7)]
    raise ValueError("Output range exceeds the bandgap panel")


def _sweep(g, total, r2, data):
    left = 282 if total else 35
    values = [sum(terms(t, r2)) * 1000 for t in range(-40, 126)]
    if total:
        trace = values + [(a + b) * 1000 for _, a, b in data]
        yt = _range(trace)
    else:
        yt = [300, 400, 500, 600, 700, 800]

    def x(t):
        return left + 210 * (t + 40) / 165

    def y(mv):
        return 329 - (mv - yt[0]) * 95 / (yt[-1] - yt[0]) if total else 329 - (mv - 300) * 0.19

    xt = [-40, -10, 20, 50, 80, 110, 125]
    _axes(g, x, y, xt, yt, "Temperature (°C)")
    label(g, left + 25, 210, sub("V", "REF") + [(" (mV)", False)] if total else "Voltage (mV)")
    reserve(g, left + 148, 227, 113, 12, legend=True)
    line(g, (left + 96, 227), (left + 110, 227), INK, 1.12, "Key")
    label(g, left + 132, 227, "Analytic")
    circle(g, left + 159, 227, 2, WHITE, INK, "Key")
    label(g, left + 182, 227, "ngspice")
    for n in [2] if total else [0, 1]:
        color = [RED, BLUE, INK][n]
        points = []
        for t in range(-40, 126):
            a, b = terms(t, r2)
            points.append((x(t), y(1000 * (a, b, a + b)[n])))
        path(g, points, color, 1.15, ["CTAT", "PTAT", "Sum"][n])
        for t, a, b in data:
            circle(g, x(t), y(1000 * (a, b, a + b)[n]), 2, WHITE, color, "DC operating point")
    if total:
        # Reserve the full text rectangle under the curve. With strong
        # temperature drift the empty corner depends on the sign of the slope.
        u, v = 387, 273.5
        spread = f"{max(values) - min(values):.2f} mV peak to peak"
        if r2 != R2:

            def bottom(center):
                return max(y(val) for i, val in enumerate(values) if abs(x(i - 40) - center) < 53)

            u = min(range(338, 437), key=bottom)
            if bottom(u) > 292:
                raise ValueError("No clear annotation space for bandgap sweep")
            v = (bottom(u) + 329 - 16) / 2
            spread = f"{max(values) - min(values):.2f} mV p-p (analytic)"
        _plot_text(g, u, v, sub("V", "REF") + sub(" = V", "EB3") + sub(" + IR", "2"))
        _plot_text(g, u, v + 16, spread, width=94 if r2 != R2 else None)
    else:
        _plot_text(g, 106, 242, sub("V", "EB3") + [("  (CTAT)", False)], RED)
        _plot_text(g, 106, 319, sub("IR", "2") + [("  (PTAT)", False)], BLUE)
    label(
        g,
        left + 105,
        366,
        ("(d)  Residual curvature" if r2 == R2 else "(d)  Reference temperature drift")
        if total
        else "(c)  Opposing temperature coefficients",
        size=8.5,
    )


def bandgap(*, data=None, r2_ohm=None):
    if data is None:
        data = samples()
    if r2_ohm is None:
        r2_ohm = round(configured("bandgap")[1] * 1000)
    validate(data, r2_ohm)
    prs, g = canvas(375)
    s = _core(group(g, "(a) Bandgap core"), r2_ohm)
    _balance(group(g, "(b) Input balance"))
    _sweep(group(g, "(c) PTAT and CTAT terms"), False, r2_ohm, data)
    _sweep(group(g, "(d) Output voltage"), True, r2_ohm, data)
    return prs, s
