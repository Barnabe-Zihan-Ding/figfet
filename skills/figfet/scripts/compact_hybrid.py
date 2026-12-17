"""Single-column implementation of the dual-output hybrid converter.

Identical power path and gate assignments to power.hybrid. Route the
four switches horizontally so both PWM loops can span the full column.
"""

from symbols import (
    BLUE,
    ORANGE,
    INK,
    amp,
    arrow,
    block,
    canvas,
    cap,
    circle,
    coil,
    dot,
    fet,
    ground,
    group,
    label,
    line,
    resistor,
    route,
    signal_path,
    sub,
    switch,
)


def hybrid_stage():
    deck, root = canvas(354, 252)
    top = group(root, "(a) Dual-output hybrid converter")
    q = group(top, "Two-phase switched-capacitor divider")
    label(q, 40, 11, "2:1 SC divider", size=8.4)
    line(q, (23, 40), (35, 40), INK, 1.45, "Supply rail")
    label(q, 29, 31, sub("V", "IN") + [(" = 4.8 V", 0)])
    route(q, [(29, 40), (29, 58), (56, 58)])
    for j, x in enumerate((64, 100, 136, 172)):
        switch(q, x, 58)
        label(q, x, 41, sub("Φ", str(1 + j % 2)))
        if j != 3:
            line(q, (x + 8, 58), (x + 28, 58))
            dot(q, x + 18, 58)
    route(q, [(180, 58), (222, 58), (222, 75)])
    ground(q, 222, 75)
    for x, u, name in [(82, 115.4, "A"), (154, 120.6, "B")]:
        route(q, [(x, 58), (x, 23), (u, 23)])
        label(q, x, 13, name)
    cap(q, 118, 23, False)
    label(q, 118, 12, sub("C", "F"))
    route(q, [(118, 58), (118, 84), (10, 84), (10, 248)])
    dot(q, 118, 84)
    line(q, (118, 84), (163, 84))
    line(q, (163, 84), (163, 92.4))
    cap(q, 163, 95)
    line(q, (163, 97.6), (163, 106))
    ground(q, 163, 106)
    label(q, 176, 95, sub("C", "X"))
    label(q, 65, 74, sub("V", "X") + sub(" = V", "IN") + [(" / 2 = 2.4 V", 0)])
    for i, (c, duty, rl) in enumerate([(BLUE, 0.75, 4.5), (ORANGE, 0.5, 6)], 1):
        k = str(i)
        y = 133 + 115 * (i - 1)
        q = group(top, "Synchronous buck " + k)
        if i == 1:
            dot(q, 10, y)
        route(q, [(10, y), (88, y), (88, y + 13)])
        arrow(q, (14, y), (30, y), INK, 1.05, 4.6)
        label(q, 22, y - 8, sub("i", "X" + k))
        hi = fet(group(q, "High-side NMOS"), 88, y + 21)
        lo = fet(group(q, "Low-side NMOS"), 88, y + 63)
        line(q, hi["S"], lo["D"])
        line(q, lo["S"], (88, y + 80))
        ground(q, 88, y + 80)
        v = y + 42
        dot(q, 88, v)
        line(q, (88, v), (102, v))
        coil(q, 118, v)
        label(q, 102, v - 12, sub("V", "SW" + k))
        label(q, 125, v - 16, sub("L", k))
        line(q, (134, v), (206, v))
        for a, gap in [(146, 2.6), (173, 13)]:
            dot(q, a, v)
            line(q, (a, v), (a, v + 21 - gap))
            line(q, (a, v + 21 + gap), (a, v + 38))
            ground(q, a, v + 38)
        cap(q, 146, v + 21)
        label(q, 133, v + 21, sub("C", "O" + k))
        resistor(q, 173, v + 21)
        label(q, 160, v + 18, sub("R", "L" + k))
        label(q, 159, v + 31, f"{rl:g} Ω", size=7.1)
        dot(q, 186, v)
        line(q, (186, v), (186, v - 20))
        circle(q, 186, v - 20)
        label(q, 186, v - 29, sub("V", "O" + k) + [(f" = {2.4 * duty:g} V", 0)], c)
        signal_path(q, [(140, v - 8), (174, v - 8)], c)
        label(q, 154, v - 18, sub("i", "L" + k), c)
        q = group(top, "Negative feedback " + k)
        ea = amp(q, 206, v + 9, 1, False, "EA")
        line(q, (191, v + 18), ea["+"])
        circle(q, 191, v + 18)
        label(q, 194, v + 30, sub("V", "REF" + k))
        arrow(q, (190, v), (202, v), c, 0.88, 4.0)
        block(q, 16, y + 11, 40, 62)
        label(q, 36, y + 29, "PWM")
        label(q, 36, y + 40, "driver")
        for p, name, h in [(hi, "H", 21), (lo, "L", 63)]:
            line(q, (56, y + h), p["G"])
            label(q, 65, y + h - 9, sub("D", name + k), c)
        route(q, [ea["out"], (246, v + 9), (246, y - 16), (36, y - 16), (36, y + 3)], c)
        arrow(q, (36, y + 3), (36, y + 11), c)
        arrow(q, (142, y - 16), (108, y - 16), c, 1.06, 4.8)
        label(q, 125, y - 7, sub("V", "C" + k), c)
        label(q, 36, y + 56, sub("D", k) + [(f" = {100 * duty:.0f}%", 0)], c)
    label(top, 126, 346, "(a)  Dual-output hybrid converter", size=8.5)
    return deck
