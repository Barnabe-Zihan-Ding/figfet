"""PMOS LDO and ideal synchronous buck. All plot coordinates are analytic."""

import math
from symbols import (
    INK,
    BLUE,
    GRID,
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
    for v in range(7):
        x = x0 + v * 29
        dashed(q, (x, 32), (x, 166), GRID)
        label(q, x, 176, str(v), size=7.1)
    for y in (40, 66, 93, 127, 161):
        line(q, (left, y), (right, y), GRID, 0.45, "Grid")
    route(q, [(left, 66), (x0, 66), (x0, 40), (right, 40)], ORANGE, 1.18, "Load step")
    label(q, 272, 53, sub("I", "L"), ORANGE)
    arrow(q, (375, 41), (375, 65), INK, 0.6, 3.6, True)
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
    """Fixed 2:1 front end and two independent ideal PWM step-down cells."""
    prs, g = canvas(248)
    q = group(g, "Two-phase divider")
    label(q, 73, 8, "2:1 SC divider", size=8.6)
    line(q, (73, 28), (83, 28), INK, 1.45, "Supply rail")
    label(q, 78, 19, sub("V", "IN"))
    y0 = 28
    for j, y in enumerate((47, 96, 146, 195)):
        line(q, (78, y0), (78, y - 8))
        switch(q, 78, y, False, True)
        label(q, 94, y, sub("Φ", str(1 + (j % 2))), BLUE)
        y0 = y + 8
    line(q, (78, 203), (78, 218))
    ground(q, 78, 218)
    for y in [72, 171]:
        dot(q, 78, y, BLUE)
        line(q, (28, y), (78, y), BLUE)
    cap(q, 28, 121, True, BLUE)
    line(q, (28, 72), (28, 118.4), BLUE)
    line(q, (28, 123.6), (28, 171), BLUE)
    label(q, 14, 121, sub("C", "F"), BLUE)
    line(q, (78, 121), (148, 121))
    for x in [78, 117, 148]:
        dot(q, x, 121)
    label(q, 113, 110, sub("V", "X"), BLUE)
    line(q, (117, 121), (117, 168.4))
    cap(q, 117, 171)
    line(q, (117, 173.6), (117, 218))
    ground(q, 117, 218)
    label(q, 130, 171, sub("C", "X"))
    label(q, 76, 238, sub("V", "X") + sub(" ≈ V", "IN") + [(" / 2", 0)], BLUE)
    q = group(g, "Shared intermediate bus")
    line(q, (148, 28), (148, 143))
    label(q, 236, 8, "Synchronous buck cells", size=8.6)
    label(q, 412, 8, "Independent voltage loops", size=8.6)
    for i, y in enumerate([28, 143], 1):
        k = str(i)
        q = group(g, "Buck " + k)
        line(q, (148, y), (193, y))
        annotate(q, (160, y), (181, y), "current")
        label(q, 171, y - 8, sub("I", "X" + k))
        line(q, (193, y), (193, y + 12))
        switch(q, 193, y + 20, False, True)
        line(q, (193, y + 28), (193, y + 52))
        switch(q, 193, y + 60, False, True)
        line(q, (193, y + 68), (193, y + 78))
        ground(q, 193, y + 78)
        dot(q, 193, y + 40)
        label(q, 173, y + 20, sub("D", "H" + k))
        label(q, 173, y + 60, sub("D", "L" + k))
        line(q, (193, y + 40), (218, y + 40))
        coil(q, 234, y + 40)
        label(q, 234, y + 25, sub("L", k))
        label(q, 206, y + 29, sub("V", "SW" + k), size=7.35)
        line(q, (250, y + 40), (325, y + 40))
        for x in [263, 301]:
            dot(q, x, y + 40)
            gap = 2.6 if x == 263 else 13
            line(q, (x, y + 40), (x, y + 62 - gap))
            line(q, (x, y + 62 + gap), (x, y + 78))
            ground(q, x, y + 78)
        cap(q, 263, y + 62)
        resistor(q, 301, y + 62)
        label(q, 249, y + 62, sub("C", "O" + k))
        label(q, 317, y + 62, sub("R", "L" + k))
        label(q, 304, y + 30, sub("V", "O" + k))
        circle(q, 325, y + 40)
        q = group(g, "Controller " + k)
        block(q, 342, y - 7, 153, 93)
        label(q, 418, y + 4, sub("V", "O" + k) + [(" controller", 0)], size=8)
        amp(q, 459, y + 41, -1, False, "EA")
        for side, suffix in [(-1, "O" + k), (1, "REF" + k)]:
            line(q, (459, y + 41 + side * 9), (483, y + 41 + side * 9))
            circle(q, 483, y + 41 + side * 9)
            label(q, 477, y + 41 + side * 19, sub("V", suffix), size=7.3)
        arrow(q, (425, y + 41), (406, y + 41))
        block(q, 370, y + 20, 36, 42)
        label(q, 388, y + 34, "PWM", size=7.6)
        label(q, 388, y + 46, "driver", size=7.5)
        for side, suffix in [(-1, "H" + k), (1, "L" + k)]:
            arrow(q, (370, y + 41 + side * 9), (349, y + 41 + side * 9))
            label(q, 358, y + 41 + side * 19, sub("D", suffix), size=7.4)
        label(q, 417, y + 75, sub("V", "O" + k) + sub(" ≈ D", k) + sub("V", "X"), BLUE, 7.55)
    return prs
