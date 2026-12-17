"""Fully differential OTA with complementary source-degenerated output pairs.

M1/M2 are the NMOS input pair. Both PMOS loads take the detector's V_FB.
A rise in output common mode lowers V_FB, raising the first-stage drain
voltages and sinking more current at both outputs. R_S supplies local
negative feedback. The two output devices in each half conduct at rest.

Plots characterize the output stage with prescribed complementary X-node
voltages, not a closed-loop transient simulation of the input stage.
Assume matched saturated square-law output devices, negligible channel
length modulation and body effect, and an ideal high-Z common-mode sensor
amplifier. The two equal 500 kΩ sensing resistors load differential mode.
Voltages in mV, times in ns, resistance in kΩ, current in µA, C in pF.
"""

from math import cos, exp, pi, sin, sqrt

from check_wiring import audit
from symbols import (
    BLUE,
    RED,
    INK,
    GRID,
    GREY,
    WHITE,
    amp,
    annotate,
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
)

VDD, VT, RS, IQ = 1800, 600, 2, 30
CM = VDD / 2
VOV = CM - VT - RS * IQ
RM, CL, CC = 500, 5.8, 0.2
PERIOD, SWING = 16, 420
OMEGA = 2 * pi / PERIOD


def branches(vx):
    """Return physical PMOS and NMOS currents for a driver gate voltage.

    With device voltage headroom h and i = K (h − R_S i)^2,
    solve for the nonnegative root of the square-root equation.
    """

    def current(h):
        if h <= 0:
            return 0.0
        k = IQ / VOV**2
        return k * (2 * h / (1 + sqrt(1 + 4 * RS * k * h))) ** 2

    return current(VDD - vx - VT), current(vx - VT)


def drive(t):
    return CM - SWING * sin(OMEGA * t)


def _slope(t, v):
    ip, inn = branches(drive(t))
    return (ip - inn - v / RM - CC * SWING * OMEGA * cos(OMEGA * t)) / (CL + CC)


def response(steps=128):
    """Periodic VO+ deviation from midrail, with VO− its reflection.

    Half-wave symmetry gives v(T/2) = -v(0). A homogeneous perturbation
    decays by exp[-T/(2 R_M (C_L + C_C))] over this interval.
    """
    if steps < 16 or steps % 4:
        raise ValueError("choose at least 16 steps divisible by four")
    dt = PERIOD / steps

    def half(v):
        output = [v]
        for i in range(steps // 2):
            t = i * dt
            a = dt * _slope(t, v)
            b = dt * _slope(t + dt / 2, v + a / 2)
            c = dt * _slope(t + dt / 2, v + b / 2)
            d = dt * _slope(t + dt, v + c)
            v += (a + 2 * b + 2 * c + d) / 6
            output.append(v)
        return output

    gain = exp(-PERIOD / (2 * RM * (CL + CC)))
    samples = half(-half(0)[-1] / (1 + gain))
    result = samples[:-1] + [-v for v in samples]
    for i, v in enumerate(result):
        # Both drain voltages must satisfy the saturation bounds.
        if abs(CM + v - drive(i * dt)) >= VT:
            raise ValueError("output compliance exceeded")
    return [(dt * i, v) for i, v in enumerate(result)]


def _port(g, x, y, tag, c=INK, dx=0, dy=-9):
    circle(g, x, y, color=c)
    label(g, x + dx, y + dy, sub("V", tag), c)


def _plate(g, x, y, vertical=True):
    for d in [-3, 3]:
        a, b = ((x - 5, y + d), (x + 5, y + d)) if vertical else ((x + d, y - 5), (x + d, y + 5))
        line(g, a, b, INK, 1.35, "Capacitor plate")


def _core(root, *, compact=False):
    # Reflow the electrical skeleton, keeping native device sizes fixed.
    center, a_off, x_off, d_off, o_off = (
        (126, 41, 67, 95, 116) if compact else (252, 76, 124, 188, 228)
    )
    rail = d_off + (5 if compact else 6)
    input_run, output_run = (25, 28) if compact else (39, 54)
    load_y, load_gnd = (116, 145) if compact else (135, 158)

    g = group(root, "Differential OTA / devices and bias")
    pins, expected = {}, {}
    wires, dots = [], []

    def pin(key, p, net):
        pins[key] = p
        expected[key] = net

    def mos(layer, idx, x, y, pm, s, drain, gate, source):
        dev = group(layer, "M" + str(idx))
        anchors = fet(dev, x, y, pm, s)
        for suffix, net in zip("DGS", (drain, gate, source)):
            pin(f"M{idx}.{suffix}", anchors[suffix], net)
        label(dev, x - 11 * s, y, sub("M", str(idx)))

    def net(layer, *points, rail=False):
        wires.append(points)
        for a, b in zip(points, points[1:]):
            line(layer, a, b, INK, 1.45 if rail else 0.75, "Supply rail" if rail else "Wire")

    def join(layer, x, y):
        dots.append((x, y))
        dot(layer, x, y)

    def earth(layer, id_, x, y):
        ground(layer, x, y)
        pin(id_, (x, y), id_)

    pin("VDD.L", (center - rail, 18), "vdd")
    pin("VDD.R", (center + rail, 18), "vdd")
    net(g, (center - rail, 18), (center + rail, 18), rail=True)
    label(g, center, 8, [*sub("V", "DD"), (" = 1.8 V", False)])
    net(g, (center - a_off + 15, 67), (center + a_off - 15, 67))
    net(g, (center, 67), (center, 44))
    join(g, center, 67)
    _port(g, center, 44, "FB")
    pin("CTRL", (center, 44), "fb")
    net(
        g,
        (center - a_off, 128),
        (center - a_off, 144),
        (center + a_off, 144),
        (center + a_off, 128),
    )
    join(g, center, 144)
    mos(g, 5, center, 169, False, -1, "tail", "bn", "gt")
    net(g, (center, 144), (center, 161))
    net(g, (center - 15, 169), (center - 30, 169))
    pin("BIAS", (center - 30, 169), "bn")
    _port(g, center - 30, 169, "BN")
    net(g, (center, 177), (center, 191))
    earth(g, "gt", center, 191)

    for idx, (s, c, pol) in enumerate([(-1, RED, "+"), (1, BLUE, "−")]):
        # Inner pair and its matched active loads.
        h = group(root, "Output " + pol + " / common-source pair")
        branch = group(root, "Input " + pol + " / common gate control")
        a, x, d, o = (center + s * t for t in [a_off, x_off, d_off, o_off])
        u, v, y = "x" + pol, "in" + pol, "out" + pol
        mos(branch, 1 + idx, a, 120, False, -s, u, v, "tail")
        mos(branch, 3 + idx, a, 67, True, -s, u, "fb", "vdd")
        net(branch, (a, 18), (a, 59))
        join(branch, a, 18)
        net(branch, (a, 75), (a, 112))
        net(branch, (a - 15 * s, 120), (a - input_run * s, 120))
        pin("IN" + pol, (a - input_run * s, 120), v)
        _port(branch, a - input_run * s, 120, "IN" + pol)
        net(branch, (a, 91), (x, 91))
        join(branch, a, 91)
        join(branch, x, 91)
        label(branch, (a + x) / 2, 81, sub("V", "X" + pol), c)
        # Source degeneration, direct complementary drive, Miller path and load.
        mos(h, 6 + 2 * idx, d, 72, True, -s, y, u, "sp" + pol)
        mos(h, 7 + 2 * idx, d, 136, False, -s, y, u, "sn" + pol)
        net(h, (d, 18), (d, 28))
        join(h, d, 18)
        net(h, (d, 54), (d, 64))
        net(h, (d, 80), (d, 128))
        net(h, (d, 144), (d, 154))
        net(h, (d, 180), (d, 191))
        earth(h, "gs" + pol, d, 191)
        for role, yy, net1, net2 in [
            ("P", 41, "vdd", "sp" + pol),
            ("N", 167, "sn" + pol, "gs" + pol),
        ]:
            resistor(h, d, yy)
            pin("RS" + role + pol + ".A", (d, yy - 13), net1)
            pin("RS" + role + pol + ".B", (d, yy + 13), net2)
            label(h, d + (12 if compact else -14) * s, yy, sub("R", "S"))
        net(h, (d - 15 * s, 72), (x, 72), (x, 136), (d - 15 * s, 136))
        cc = (x + d) // 2
        _plate(h, cc, 106, False)
        label(h, cc, 96, sub("C", "C"))
        net(h, (x, 106), (cc - 3 * s, 106))
        pin("CC" + pol + ".X", (cc - 3 * s, 106), u)
        join(h, x, 106)
        # Offset top and bottom tees to keep crossing semantics unique.
        net(h, (d, 106), (cc + 3 * s, 106))
        pin("CC" + pol + ".O", (cc + 3 * s, 106), y)
        join(h, d, 106)
        net(h, (d, 94), (d + output_run * s, 94))
        pin("O" + pol, (d + output_run * s, 94), y)
        _port(h, d + output_run * s, 94, "O" + pol, c, dx=(-8 if compact else -5) * s)
        join(h, d, 94)
        net(h, (o, 94), (o, load_y - 3))
        join(h, o, 94)
        _plate(h, o, load_y)
        label(h, o - (12 if compact else 11) * s, load_y, sub("C", "L"))
        pin("CL" + pol + ".H", (o, load_y - 3), y)
        pin("CL" + pol + ".L", (o, load_y + 3), "gl" + pol)
        net(h, (o, load_y + 3), (o, load_gnd))
        earth(h, "gl" + pol, o, load_gnd)

        layer = group(root, "Active drive " + pol + " / selected time")
        # The two active output currents peak simultaneously.
        k = 1 if idx == 0 else -1
        y0, y1 = (25, 86) if k > 0 else (112, 184)
        if compact:
            y0, y1 = (27, 75) if idx == 0 else (156, 191)
            arrow_x = d + 22 * s
        else:
            arrow_x = d + 21 * s
        annotate(layer, (arrow_x, y0), (arrow_x, y1), "stronger", c)
        if not compact:
            label(
                layer,
                arrow_x + 10 * s,
                55 if idx == 0 else 116,
                sub("I", ("P" if k > 0 else "N") + pol),
                c,
            )
        vx = CM + s * SWING
        pulse = [
            (
                x + (it - 32) * (0.58 if compact else 1),
                44 + (CM - drive(PERIOD * it / 64)) * (-s) * 0.024,
            )
            for it in range(65)
        ]
        label(
            layer,
            x if compact else pulse[16][0],
            26 if compact else pulse[16][1] - s * 9,
            f"{vx:.0f} mV",
            c,
            size=7.1,
        )
        ip, inn = branches(vx)
        for name, value, yy in [("P", ip, 160), ("N", inn, 177)]:
            label(
                layer,
                x - 4 * s if compact else x,
                yy,
                [*sub("I", name + pol), (f" = {value:.0f} µA", False)],
                c if value else GREY,
            )
        dashed(layer, (pulse[0][0], 44), (pulse[-1][0], 44), GREY, 0.5)
        path(layer, pulse, c, 1.18, "Gate excursion")
        circle(layer, *pulse[16], 1.9, c, INK, "Sample")
    spec = dict(pins=pins, expected=expected, wires=wires, dots=dots)
    errors = audit(spec)
    if errors:
        raise ValueError(errors)
    return spec


def _cmfb(g):
    # A matched divider presents V_CM to the inverting input.
    for s, c, pol in [(-1, RED, "+"), (1, BLUE, "−")]:
        x = 68 + 29 * s
        _port(g, 68 + 56 * s, 248, "O" + pol, c)
        resistor(g, x, 248, False)
        label(g, x, 237, sub("R", "M"))
        line(g, (68 + 56 * s, 248), (x + 13 * s, 248))
        line(g, (x - 13 * s, 248), (68, 248))
    dot(g, 68, 248)
    pins = amp(g, 78, 282, plus_top=False)
    line(g, (68, 248), (68, 273))
    line(g, (68, 273), pins["-"])
    label(g, 54, 263, sub("V", "CM"))
    line(g, (30, 291), pins["+"])
    _port(g, 30, 291, "REF", dx=-14, dy=0)
    line(g, pins["out"], (132, 282))
    _port(g, 132, 282, "FB", dx=-4)
    label(g, 72, 310, [*sub("V", "REF"), (" = 0.9 V", False)])
    label(g, 72, 323, [*sub("R", "M"), (" = 500 kΩ", False)])
    label(g, 72, 351, "(b)  Common-mode feedback", size=8.4)


def _frame(g, x0, x1, xt, yt, xtitle, ytitle):
    lo, hi = 238, 317
    for x, tag in xt:
        if x0 < x < x1 and not (tag == "900" or tag == "4"):
            line(g, (x, lo), (x, hi), GRID, 0.4, "Vertical grid")
        label(g, x, hi + 9, tag, size=7.1)
    for y, tag in yt:
        if lo < y < hi:
            line(g, (x0, y), (x1, y), GRID, 0.4, "Horizontal grid")
        label(g, x0 - 12, y, tag, size=7.1)
    path(g, [(x0, lo), (x1, lo), (x1, hi), (x0, hi), (x0, lo)], INK, 0.78, "Axes")
    label(g, (x0 + x1) / 2, 338, xtitle)
    label(g, x0 - 26, (lo + hi) / 2, ytitle).rotation = 270


def _currents(g):
    def x(v):
        return 185 + 130 * (v - 480) / 840

    def y(i):
        return 317 - 79 * i / 120

    _frame(
        g,
        185,
        315,
        [(x(v), str(v)) for v in (480, 690, 900, 1110, 1320)],
        [(y(i), str(i)) for i in (0, 30, 60, 90, 120)],
        [*sub("V", "X"), (" (mV)", False)],
        "Current (µA)",
    )
    for n, c in enumerate([RED, BLUE]):
        points = [(x(v), y(branches(v)[n])) for v in range(480, 1321, 4)]
        path(g, points, c, 1.24, ("PMOS source current", "NMOS sink current")[n])
    for xx, text, c in [(225, "P", RED), (275, "N", BLUE)]:
        label(g, xx, 251, sub("I", text), c)
    circle(g, x(CM), y(IQ), 2.0, WHITE, INK, "Equilibrium")
    label(g, 250, 268, [*sub("I", "Q"), (" = 30 µA", False)])
    annotate(g, (250, 274), (250, 293), "leader")
    label(g, 250, 229, [*sub("R", "S"), (" = 2 kΩ", False)])
    label(g, 250, 351, "(c)  Class-AB output cell", size=8.4)


def _load(g):
    def x(t):
        return 358 + t * 8.5

    def y(v):
        return 277.5 - 79 * v / 120

    _frame(
        g,
        358,
        494,
        [(x(t), str(t)) for t in (0, 4, 8, 12, 16)],
        [(y(v), str(v).replace("-", "−")) for v in (-60, -30, 0, 30, 60)],
        "Time (ns)",
        "Excursion (mV)",
    )
    samples = response()
    dashed(g, (x(4), 238), (x(4), 317), GREY, 0.56)
    for s, c, pol in [(1, RED, "+"), (-1, BLUE, "−")]:
        path(g, [(x(t), y(s * v)) for t, v in samples], c, 1.22, "Output " + pol)
        circle(g, x(4), y(s * samples[32][1]), 2.0, c, INK, "Sample")
        label(g, 432, 277.5 - 13 * s, sub("ΔV", "O" + pol), c)
    label(
        g,
        426,
        229,
        [*sub("C", "L"), (" = 5.8 pF    ", False), *sub("C", "C"), (" = 0.2 pF", False)],
    )
    label(g, 426, 351, "(d)  Differential load response", size=8.4)


def class_ab():
    deck, root = canvas(360)
    a = group(root, "(a) Differential Class-AB OTA")
    _core(a)
    label(a, 252, 211, "(a)  Fully differential Class-AB OTA at t = 4 ns", size=8.4)
    _cmfb(group(root, "(b) Common-mode feedback"))
    _currents(group(root, "(c) Output cell currents"))
    _load(group(root, "(d) Differential load response"))
    return deck


def compact_stage():
    """One-column implementation panel. All nine MOS devices retain their dimensions."""
    deck, root = canvas(219, 252)
    a = group(root, "(a) Differential Class-AB OTA")
    _core(a, compact=True)
    label(a, 126, 210, "(a)  Fully differential Class-AB OTA at t = 4 ns", size=8.4)
    return deck
