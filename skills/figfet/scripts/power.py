"""PMOS LDO and ideal synchronous buck. All plot coordinates are analytic."""

import math
from plot_grid import draw_grid, reserve
from symbols import (
    INK,
    BLUE,
    ORANGE,
    group,
    canvas,
    amp,
    block,
    switch,
    fet,
    coil,
    label,
    sub,
    line,
    route,
    arrow,
    annotate,
    signal_path,
    dot,
    dashed,
    cap,
    ground,
    circle,
    path,
    resistor,
    source,
)


def ldo():
    prs, g = canvas(217)
    q = group(g, "PMOS pass and error amplifier")
    label(q, 119, 10, "(a)  PMOS regulator", size=8.6)
    line(q, (16, 44), (49, 44))
    circle(q, 16, 44)
    label(q, 16, 34, sub("V", "IN"))
    fet(q, 57, 44, True, 1, True)
    label(q, 57, 34, sub("M", "P"))
    line(q, (65, 44), (230, 44))
    annotate(q, (83, 35), (111, 35), "current", BLUE)
    label(q, 97, 26, sub("I", "P"), BLUE)
    circle(q, 230, 44)
    label(q, 225, 34, sub("V", "OUT"))
    amp(q, 100, 101, -1, True, "EA")
    route(q, [(66, 101), (57, 101), (57, 59)])
    label(q, 44, 83, sub("V", "G"))
    line(q, (100, 110), (120, 110))
    circle(q, 120, 110)
    label(q, 120, 121, sub("V", "REF"))
    q = group(g, "Feedback divider")
    line(q, (100, 92), (147, 92), BLUE, 1.05, "Feedback")
    label(q, 122, 82, sub("V", "FB"), BLUE)
    for y, i in [(68, "1"), (119, "2")]:
        resistor(q, 147, y)
        label(q, 160, y, sub("R", i))
    for u, v in [(44, 55), (81, 106), (132, 150)]:
        line(q, (147, u), (147, v))
    dot(q, 147, 92, BLUE)
    ground(q, 147, 150)
    q = group(g, "Capacitor and load step")
    for x in (147, 185, 220):
        dot(q, x, 44)
    for x, d in [(185, 2.6), (220, 10)]:
        line(q, (x, 44), (x, 97 - d))
        line(q, (x, 97 + d), (x, 150))
        ground(q, x, 150)
    cap(q, 185, 97)
    label(q, 201, 89, sub("C", "OUT"))
    source(q, 220, 97)
    label(q, 230, 76, sub("I", "L"), ORANGE)
    annotate(q, (228, 57), (228, 68), "current", ORANGE)
    label(
        q,
        120,
        181,
        sub("V", "FB")
        + [
            (" = βV", 0),
            ("OUT", 1),
            ("     β = R", 0),
            ("2", 1),
            (" / (R", 0),
            ("1", 1),
            (" + R", 0),
            ("2", 1),
            (")", 0),
        ],
        size=8.2,
    )
    label(q, 120, 201, sub("V", "OUT") + [(" ≈ V", 0), ("REF", 1), (" / β", 0)], BLUE, 8.4)
    q = group(g, "Normalized load transient")
    label(q, 380, 10, "(b)  Load step with a critically damped response", size=8.6)
    left, right, x0 = 289, 492, 318
    ticks = [x0 + v * 29 for v in range(7)]
    draw_grid(q, (left, 32, right, 166), ticks, (40, 66, 93, 127, 161), transient=True)
    path(q, [(left, 32), (right, 32), (right, 166), (left, 166), (left, 32)], INK, 0.78, "Axes")
    reserve(q, 392, 53, 16, 11)
    reserve(q, 355, 84, 72, 11)
    reserve(q, 426, 148, 50, 11)
    for v, x in enumerate(ticks):
        label(q, x, 176, str(v), size=7.1)
    route(q, [(left, 66), (x0, 66), (x0, 40), (right, 40)], ORANGE, 1.18, "Load step")
    label(q, 272, 53, sub("I", "L"), ORANGE)
    arrow(q, (376, 41), (376, 65), INK, 0.6, 3.6, True)
    label(q, 392, 53, sub("ΔI", "L"), ORANGE)
    label(q, 279, 93, "0", size=7.2)
    label(q, 272, 161, "−1/e", size=7.2)
    label(
        q, 355, 84, sub("ΔV", "OUT") + sub(" C", "OUT") + sub(" / (ΔI", "L") + [(" τ)", 0)], BLUE
    )
    curve = [(left, 93)] + [
        (x0 + 29 * j / 50, 93 + 68 * (j / 50) * math.exp(1 - j / 50)) for j in range(301)
    ]
    path(q, curve, BLUE, 1.22, "Normalized voltage deviation")
    circle(q, 347, 161, 1.75, ORANGE, ORANGE, "Peak deviation")
    arrow(q, (392, 150), (350, 160), INK, 0.62, 3.6)
    label(q, 426, 148, "Peak at t = τ", size=7.5)
    label(q, 405, 201, "Time  (t / τ)", size=8.1)
    return prs


def phase(g, dx, high):
    c = ORANGE if high else BLUE
    q = group(g, "High-side interval" if high else "Low-side interval")
    label(
        q,
        dx + 124,
        9,
        "(a)  High-side conduction" if high else "(b)  Low-side conduction",
        size=8.55,
    )
    a, b = (c, INK) if high else (INK, c)
    x = dx + 86
    for left, right in [(16, 42), (58, 86)]:
        line(q, (dx + left, 51), (dx + right, 51), a, 1.1 if high else 0.75)
    circle(q, dx + 16, 51)
    label(q, dx + 16, 41, sub("V", "IN"))
    switch(q, dx + 50, 51, high, False, a)
    label(q, dx + 50, 32, sub("S", "H"), a)
    label(q, x, 40, sub("V", "SW"))
    line(q, (x, 51), (x, 73), b, 1.08 if not high else 0.75)
    switch(q, x, 81, not high, True, b)
    line(q, (x, 89), (x, 109), b, 1.08 if not high else 0.75)
    ground(q, x, 109)
    label(q, x + 15, 81, sub("S", "L"), b)
    line(q, (x, 51), (x + 37, 51), c, 1.07)
    coil(q, x + 53, 51, c)
    line(q, (x + 69, 51), (dx + 232, 51), c, 1.07)
    label(q, x + 53, 34, "L")
    label(q, x + 53, 73, sub("I", "L"), c)
    if high:
        signal_path(q, [(dx + 18, 61), (dx + 176, 61)], c, width=1.76)
    else:
        signal_path(q, [(x - 15, 102), (x - 15, 61), (dx + 176, 61)], c)
    for node in (x, dx + 184, dx + 218):
        dot(q, node, 51, c)
    for node, d in ((dx + 184, 2.6), (dx + 218, 13)):
        line(q, (node, 51), (node, 81 - d))
        line(q, (node, 81 + d), (node, 109))
        ground(q, node, 109)
    resistor(q, dx + 218, 81)
    cap(q, dx + 184, 81)
    label(q, dx + 169, 81, sub("C", "O"))
    label(q, dx + 233, 81, sub("R", "L"))
    label(q, dx + 227, 40, sub("V", "O"))
    circle(q, dx + 232, 51)
    if high:
        eq = sub("dI", "L") + sub(" / dt = (V", "IN") + sub(" − V", "O") + [(") / L", 0)]
    else:
        eq = sub("dI", "L") + sub(" / dt = −V", "O") + [(" / L", 0)]
    label(q, dx + 121, 125, eq, c, 7.9)


def buck():
    prs, g = canvas(267)
    phase(g, 1, True)
    phase(g, 252, False)
    t = group(g, "Steady-state CCM timing")
    for j in range(3):
        x = 58 + j * 144
        dashed(t, (x, 153), (x, 230))
        dashed(t, (x + 54, 153), (x + 54, 230))
        route(
            t,
            [(x, 183), (x, 162), (x + 54, 162), (x + 54, 183), (x + 144, 183)],
            INK,
            0.91,
            "Switch voltage",
        )
        line(t, (x, 226), (x + 54, 198), ORANGE, 1.2, "Rising current")
        line(t, (x + 54, 198), (x + 144, 226), BLUE, 1.2, "Falling current")
        if j == 0:
            for u, v, value, c in [(x, x + 54, "D", ORANGE), (x + 54, x + 144, "(1 − D)", BLUE)]:
                arrow(t, (u + 1, 151), (v - 1, 151), c, 0.64, 3.6, True)
                label(t, (u + v) / 2, 143, [(value + "T", 0), ("S", 1)], c, 7.4)
    label(t, 23, 172, sub("V", "SW"))
    label(t, 45, 162, sub("V", "IN"), size=7.1)
    label(t, 46, 183, "0", size=7.1)
    label(t, 22, 213, sub("I", "L"))
    dashed(t, (48, 212), (495, 212), GREY2, 0.44)
    label(t, 45, 205, sub("I", "O"), size=7.1)
    arrow(t, (281, 198), (281, 226), INK, 0.59, 3.4, True)
    label(t, 297, 198, sub("ΔI", "L"), size=7.25)
    arrow(t, (53, 236), (495, 236), INK, 0.68)
    label(t, 493, 245, "t")
    label(t, 252, 256, "(c)  Ideal continuous conduction at D = 3/8", size=8.4)
    return prs


GREY2 = "7F7F7F"


def hybrid():
    """2:1 flying-capacitor divider and two closed, ideal buck loops.

    D is the high-side duty. The composite PWM and level-shifting driver
    provides complementary gates with zero dead time. The error amplifier
    raises D for positive reference error. Aligned carriers, stiff VX, CCM,
    negligible output ripple and lossless conversion are assumed. The NMOS
    high-side source is at SW. Gates need a supply above VX in the on state.
    """
    prs, root = canvas(364)
    power = group(root, "(a) Dual-output hybrid converter")
    q = group(power, "Two-phase switched-capacitor divider")
    label(q, 63, 10, "2:1 SC divider", size=8.4)
    vin = 4.8
    vx = vin / 2
    freq, inductance = 2e6, 1.5e-6
    period = 1e9 / freq
    channels = []
    for duty, rl, color in [(0.75, 4.5, BLUE), (0.5, 6.0, ORANGE)]:
        vo = duty * vx
        dc = vo / rl
        ripple = (vx - vo) * duty / (inductance * freq)
        if dc <= ripple / 2 or abs(ripple - vo * (1 - duty) / (inductance * freq)) > 1e-12:
            raise ValueError("check CCM and volt-second balance")
        channels.append((duty, rl, color, vo, dc, ripple))

    line(q, (55, 32), (67, 32), INK, 1.45, "Supply rail")
    label(q, 61, 23, sub("V", "IN") + [(f" = {vin:g} V", 0)])
    prev = 32
    for j, y in enumerate([49, 89, 129, 169]):
        line(q, (61, prev), (61, y - 8))
        switch(q, 61, y, False, True)
        label(q, 76, y, sub("Φ", str(1 + j % 2)))
        prev = y + 8
    line(q, (61, 177), (61, 193))
    ground(q, 61, 193)
    for y in [69, 149]:
        line(q, (28, y), (61, y))
        dot(q, 61, y)
    cap(q, 28, 109)
    line(q, (28, 69), (28, 106.4))
    line(q, (28, 111.6), (28, 149))
    label(q, 14, 109, sub("C", "F"))
    label(q, 19, 69, "A")
    label(q, 19, 149, "B")
    line(q, (61, 109), (127, 109))
    for x in [61, 96, 127]:
        dot(q, x, 109)
    line(q, (96, 109), (96, 146.4))
    cap(q, 96, 149)
    line(q, (96, 151.6), (96, 193))
    ground(q, 96, 193)
    label(q, 109, 149, sub("C", "X"))
    label(q, 100, 101, sub("V", "X") + [(f" = {vx:g} V", 0)])
    label(q, 62, 210, sub("V", "X") + sub(" = V", "IN") + [(" / 2", 0)])
    line(q, (127, 24), (127, 134))

    for i, (duty, rl, c, vo, dc, ripple) in enumerate(channels, 1):
        k = str(i)
        y = 24 + 110 * (i - 1)
        q = group(power, "Synchronous buck " + k)
        route(q, [(127, y), (261, y), (261, y + 13)])
        arrow(q, (142, y), (170, y), INK, 1.05, 4.6)
        label(q, 156, y - 8, sub("i", "X" + k))
        hi = fet(group(q, "High-side NMOS"), 261, y + 21)
        lo = fet(group(q, "Low-side NMOS"), 261, y + 63)
        line(q, hi["S"], lo["D"])
        line(q, lo["S"], (261, y + 80))
        ground(q, 261, y + 80)
        dot(q, 261, y + 42)
        line(q, (261, y + 42), (283, y + 42))
        coil(q, 299, y + 42)
        label(q, 276, y + 30, sub("V", "SW" + k))
        label(q, 300, y + 26, sub("L", k))
        line(q, (315, y + 42), (449, y + 42))
        for x in [338, 374]:
            dot(q, x, y + 42)
            gap = 2.6 if x == 338 else 13
            line(q, (x, y + 42), (x, y + 63 - gap))
            line(q, (x, y + 63 + gap), (x, y + 80))
            ground(q, x, y + 80)
        cap(q, 338, y + 63)
        label(q, 324, y + 63, sub("C", "O" + k))
        resistor(q, 374, y + 63)
        label(q, 401, y + 63, sub("R", "L" + k) + [(f" = {rl:g} Ω", 0)])
        dot(q, 408, y + 42)
        line(q, (408, y + 42), (408, y + 21))
        circle(q, 408, y + 21)
        label(q, 408, y + 12, sub("V", "O" + k) + [(f" = {vo:g} V", 0)], c)
        signal_path(q, [(326, y + 34), (366, y + 34)], c)
        label(q, 346, y + 24, sub("i", "L" + k), c)
        q = group(power, "Negative feedback " + k)
        ea = amp(q, 449, y + 51, 1, False, "EA")
        line(q, (432, y + 60), ea["+"])
        circle(q, 432, y + 60)
        label(q, 435, y + 74, sub("V", "REF" + k))
        arrow(q, (417, y + 42), (442, y + 42), c, 0.88, 4.0)
        block(q, 162, y + 11, 48, 62)
        label(q, 186, y + 29, "PWM")
        label(q, 186, y + 40, "driver")
        for p, s, d in [(hi, "H", 21), (lo, "L", 63)]:
            line(q, (210, y + d), p["G"])
            label(q, 227, y + d - 9, sub("D", s + k), c)
        # Cross the power rail without a junction when returning to the PWM input.
        route(q, [ea["out"], (494, y + 51), (494, y - 14), (186, y - 14), (186, y + 3)], c)
        arrow(q, (186, y + 3), (186, y + 11), c)
        arrow(q, (399, y - 14), (353, y - 14), c, 1.06, 4.8)
        label(q, 376, y - 5, sub("V", "C" + k), c)
        label(q, 186, y + 56, sub("D", k) + [(f" = {100 * duty:.0f}%", 0)], c)

    label(power, 252, 226, "(a)  Dual-output hybrid converter", size=8.5)
    waves = group(root, "(b) PWM commands and inductor currents")
    flow = group(root, "(c) Ideal power split")

    def tx(t):
        return 40 + 115 * t

    def iy(i):
        return 331 - 95 * i

    for t in range(3):
        dashed(waves, (tx(t), 238), (tx(t), 333), "AFAFAF", 0.5)
        label(waves, tx(t), 340, str(int(t * period)), size=7)
    for i, (duty, _, c, vo, dc, ripple) in enumerate(channels, 1):
        y = 248 + 16 * (i - 1)
        k = str(i)
        pts = []
        amps = []
        for j in range(2):
            x1, x2, x3 = tx(j), tx(j + duty), tx(j + 1)
            pts.extend(
                [(x1, y), (x1, y - 9), (x2, y - 9), (x2, y), (x3, y)]
                if j == 0
                else [(x1, y - 9), (x2, y - 9), (x2, y), (x3, y)]
            )
            amps.extend([(x1, iy(dc - ripple / 2)), (x2, iy(dc + ripple / 2))])
            dashed(waves, (x2, y), (x2, iy(dc + ripple / 2)), c, 0.45)
            label(waves, (x1 + x2) / 2, y - 4, f"{duty * period:g} ns", c, size=7)
        amps.append((tx(2), iy(dc - ripple / 2)))
        label(waves, 20, y - 4, sub("D", "H" + k), c)
        path(waves, pts, c, 1.12, "High-side command " + k)
        label(waves, 20, iy(dc), sub("i", "L" + k), c)
        dashed(waves, (tx(0), iy(dc)), (tx(2), iy(dc)), c, 0.48)
        path(waves, amps, c, 1.16, "Inductor current " + k)
        label(waves, 290, iy(dc), f"{dc * 1000:g} mA", c)
    line(waves, (tx(0), 332), (tx(2), 332), INK, 0.72, "Time axis")
    label(waves, 292, 340, "t (ns)")
    label(waves, 153, 355, "(b)  PWM commands and inductor currents", size=8.4)

    # Vertical ribbon thickness carries power. Both branches use identical
    # interpolation on their two edges, so the thickness stays exact.
    powers = [v * i for _, _, _, v, i, _ in channels]
    total = sum(powers)
    label(flow, 405, 242, "Lossless conversion")
    y0 = 268
    band = 42
    block(flow, 321, y0, 4, band, c=INK, fill=INK)
    label(flow, 344, 253, sub("P", "IN") + [(f" = {1000 * total:.0f} mW", 0)])
    for i, watts in enumerate(powers):
        c = channels[i][2]
        yc = [268, 316][i]
        width = band * watts / total
        curve = []
        for n in range(61):
            f = n / 60
            t = f * f * (3 - 2 * f)
            curve.append((325 + 81 * f, y0 + (yc - width / 2 - y0) * t))
        poly = curve + [(x, y + width) for x, y in curve[::-1]]
        fill = ["DCDCFF", "FFE4C9"][i]
        path(flow, poly, fill, 0.01, "Branch power " + str(i + 1), True)
        for row in (curve, [(x, y + width) for x, y in curve]):
            path(flow, row, c, 0.56, "Stream boundary")
        block(flow, 406, yc - width / 2, 4, width, c=c, fill=c)
        label(
            flow, 454, yc - 6, sub("P", "O" + str(i + 1)) + [(f" = {watts * 1000:.0f} mW", 0)], c
        )
        vo, dc = channels[i][3:5]
        label(flow, 454, yc + 7, f"{vo:g} V × {1000 * dc:g} mA")
        y0 += width
    label(
        flow,
        403,
        339,
        sub("f", "SW")
        + [(f" = {freq / 1e6:g} MHz     ", 0)]
        + sub("L", "1")
        + sub(" = L", "2")
        + [(f" = {inductance * 1e6:g} µH", 0)],
    )
    label(flow, 405, 355, "(c)  Ideal power split", size=8.4)
    return prs
