"""Integer-N charge-pump PLL with reset overlap and a passive loop filter.

The three time windows are independent, single-edge comparisons. DFFs have
rising clocks, asynchronous active-high resets and data tied high. t_R is
the delay between coincident Q highs and clearing both flip-flops. Equal
pump currents cancel during reset. Positive current enters the loop filter.
The VCO input is high impedance and the tuning gain is positive.

The two branches of the passive filter are C_P and the R_Z, C_Z series
combination. Their response below starts from equal capacitor voltages.
One horizontal print point represents a common time unit internally. For
the illustrative voltage response choose C_Z / C_P = 4 and a filter pole
time constant of 11 time units. Each window uses the same scale.
"""

import math
from colors import VECTOR
from symbols import (
    INK,
    BLUE,
    GREY,
    ORANGE,
    WHITE,
    annotate,
    arrow,
    block,
    canvas,
    cap,
    circle,
    dashed,
    dot,
    finish_deck,
    ground,
    group,
    label,
    line,
    path,
    resistor,
    route,
    signal_path,
    source,
    sub,
    switch,
)

GREEN = VECTOR["cancellation"]
RESET = 11
SKEW = 36
TAU = 11
CAP_RATIO = 4


def _pfd(root):
    g = group(root, "Phase-frequency detector")
    block(g, 33, 13, 106, 146, c="969696", dash=True)
    label(g, 86, 23, "PFD", size=8.4)
    for d, name, color in [(-1, "UP", ORANGE), (1, "DN", BLUE)]:
        q = group(g, "Rising-edge DFF / " + name)
        y = 85 + d * 34
        block(q, 55, y - 15, 39, 30)
        # Clock triangles face into the DFF. The lower DFF swaps D and CK.
        ck, data = y - d * 7, y + d * 7
        path(q, [(55, ck - 4), (60, ck), (55, ck + 4)], INK, 0.9, "Positive clock edge")
        label(q, 62, data, "D")
        label(q, 87, y, "Q")
        label(q, 74, y - d * 9, "R")
        line(q, (46, data), (55, data))
        label(q, 42, data, "1")
        line(q, (94, y), (127, y))
        dot(q, 127, y)
        arrow(q, (127, y), (173, y), color, 1.04, 4.6)
        label(q, 155, y - 9, name, color, 8.4)
        route(q, [(127, y), (127, 85 + d * 5), (117, 85 + d * 5)])
        route(q, [(74, y - d * 15), (74, 85 + d * 12), (43, 85 + d * 12), (43, 85)])
    q = group(g, "Coincidence and delayed asynchronous reset")
    # The two inputs of this AND are on the right. Its nose drives the delay.
    arc = [
        (105 - 10 * math.sin(math.pi * i / 32), 85 - 10 * math.cos(math.pi * i / 32))
        for i in range(33)
    ]
    path(q, [(117, 75), *arc, (117, 95), (117, 75)], INK, 1.13, "Reset AND")
    arrow(q, (95, 85), (82, 85), INK, 0.78, 3.8)
    block(q, 57, 78, 25, 14, sub("t", "R"))
    line(q, (43, 85), (57, 85))
    dot(q, 43, 85)
    label(q, 86, 147, sub("Reset delay  t", "R"))
    q = group(g, "Reference and divided clock")
    line(q, (10, 58), (55, 58))
    circle(q, 10, 58)
    label(q, 18, 48, "REF")
    line(q, (19, 112), (55, 112))
    label(q, 19, 102, "FB")
    line(q, (19, 112), (19, 175))


def _pump(root):
    g = group(root, "Bidirectional charge pump")
    line(g, (177, 14), (189, 14), INK, 1.45, "Supply rail")
    label(g, 183, 6, sub("V", "DD"))
    for d, name, color in [(-1, "UP", ORANGE), (1, "DN", BLUE)]:
        q = group(g, name + " current")
        y = 85 + d * 57
        source(q, 183, y)
        label(q, 204, y, sub("I", "CP"))
        switch(q, 183, 85 + d * 34, vertical=True, c=color)
        for a, b in [(71, 67), (47, 42), (26, 0)]:
            line(q, (183, 85 + d * a), (183, 85 + d * b))
        pts = [(197, 85 + d * 39), (197, 85 + d * 9), (228, 85 + d * 9)]
        signal_path(q, pts if d < 0 else pts[::-1], color)
    ground(g, 183, 156)
    dot(g, 183, 85)
    line(g, (183, 85), (316, 85))
    annotate(g, (207, 85), (231, 85), "current")
    label(g, 218, 66, sub("i", "CP"))
    label(g, 157, 85, "CP", size=8.4)


def _filter(root):
    q = group(root, "Passive loop filter")
    for x, y in [(247, 137), (292, 120)]:
        if x == 247:
            line(q, (x, 85), (x, 95))
            resistor(q, x, 108)
            label(q, x + 13, 108, sub("R", "Z"))
            line(q, (x, 121), (x, y - 2.6))
        else:
            line(q, (x, 85), (x, y - 2.6))
        dot(q, x, 85)
        cap(q, x, y)
        label(q, x + 13, y, sub("C", "Z" if x == 247 else "P"))
        line(q, (x, y + 2.6), (x, 156))
        ground(q, x, 156)
    label(q, 284, 75, sub("v", "CTRL"), size=8.4)
    q = group(root, "Charge per comparison")
    label(q, 271, 10, sub("Q", "CP") + sub(" = I", "CP") + [(" Δt", 0)], size=8.4)
    arrow(q, (231, 40), (310, 40), INK, 0.72, 3.7)
    arrow(q, (271, 57), (271, 18), INK, 0.72, 3.7)
    for sign, color in [(1, ORANGE), (-1, BLUE)]:
        line(
            q,
            (271, 40),
            (271 + sign * 32, 40 - sign * 17),
            color,
            1.38,
            "Charge characteristic",
        )
    label(q, 258, 22, sub("Q", "CP"))
    label(q, 304, 48, "Δt")
    label(q, 269, 64, sub("Δt = t", "FB") + sub(" − t", "REF"))


def _ring(root):
    g = group(root, "Three-stage voltage-controlled ring oscillator")
    block(g, 327, 13, 140, 146, c="969696", dash=True)
    label(g, 397, 23, "Ring VCO", size=8.4)
    route(g, [(316, 85), (316, 43), (431, 43)])
    for idx, x in enumerate((345, 385, 425)):
        q = group(g, "Inverting delay stage " + str(idx + 1))
        # The input and output ports of every cell include lead lengths.
        if idx < 2:
            dot(q, x + 6, 43)
        arrow(q, (x + 6, 43), (x + 6, 76.6), INK, 0.78, 4)
        path(q, [(x, 73), (x + 20, 85), (x, 97), (x, 73)], INK, 1.23, "Tunable inverting delay")
        circle(q, x + 22.1, 85, 2.05, WHITE, INK, "Inverting output")
        line(q, (x + 24.15, 85), (x + 40 if idx < 2 else 494, 85))
    route(g, [(455, 85), (455, 114), (337, 114), (337, 85), (345, 85)])
    dot(g, 455, 85)
    annotate(g, (424, 114), (400, 114), "flow")
    label(
        g,
        397,
        136,
        sub("K", "VCO") + sub(" = df", "OUT") + sub(" / dv", "CTRL") + [(" > 0", 0)],
    )
    circle(g, 494, 85)
    label(g, 484, 75, sub("f", "OUT"))
    dot(g, 478, 85)
    q = group(root, "Integer-N feedback")
    line(q, (478, 85), (478, 175))
    arrow(q, (478, 175), (272, 175), INK, 0.8, 4.6)
    block(q, 232, 165, 40, 20, "÷ N", size=8.5)
    line(q, (19, 175), (232, 175))
    annotate(q, (139, 175), (113, 175), "flow")
    annotate(q, (19, 156), (19, 133), "flow")
    label(q, 125, 166.5, sub("f", "FB") + sub(" = f", "OUT") + [(" / N", 0)])
    label(q, 375, 166.5, sub("At lock   f", "OUT") + sub(" = Nf", "REF"))


def _step(t):
    # Unit current step into Z(s) = (1 + s Rz Cz) / (s Ctotal (1 + s tau)).
    # The common factor 1 / Ctotal is absorbed by the plotting scale.
    if t <= 0:
        return 0
    return t - CAP_RATIO * TAU * math.expm1(-t / TAU)


def _pulse(q, x, end, y, start, stop, color, name, height=10):
    pts = [(x, y), (start, y), (start, y - height), (stop, y - height), (stop, y), (end, y)]
    path(q, pts, color, 1.08, name)


def _comparison(root, idx):
    sign = 1 - idx
    title = ("REF leads", "Edges aligned", "FB leads")[idx]
    color = (ORANGE, GREEN, BLUE)[idx]
    g = group(root, title)
    x = 42 + 154 * idx
    end = x + 142
    mid = x + 54
    ref, fb = mid - sign * SKEW / 2, mid + sign * SKEW / 2
    early, late = sorted((ref, fb))
    rst = late + RESET
    q = group(g, "Edge separation and reset delay")
    label(q, x + 71, 198, title, color, 8.4)
    for a, b, tint, name in [
        (early, late, "FFF1E3" if sign > 0 else "EAEAFC", "Net charge"),
        (late, rst, "EDEDED", "Reset overlap"),
    ]:
        if a < b:
            path(q, [(a, 211), (b, 211), (b, 350), (a, 350)], tint, 0.01, name, True)
    for u in sorted({early, late, rst}):
        dashed(q, (u, 211), (u, 350), "A0A0A0", 0.45)
    a, b = (early, late) if sign else (late, rst)
    annotate(q, (a, 211), (b, 211), "dimension")
    label(q, rst + 12, 211, "|Δt|" if sign else sub("t", "R"))
    q = group(g, "Clock and pump commands")
    _pulse(q, x, end, 229, ref, ref + 60, INK, "Reference")
    _pulse(q, x, end, 248, fb, fb + 60, INK, "Feedback")
    _pulse(q, x, end, 267, ref, rst, ORANGE, "UP")
    _pulse(q, x, end, 286, fb, rst, BLUE, "DN")
    q = group(g, "Signed net pump current")
    if sign:
        dashed(q, (x, 307), (end, 307), GREY, 0.48)
        _pulse(q, x, end, 307, early, late, color, "Net current", sign * 11)
        label(q, late + 26, 307 - sign * 11, sub("+I" if sign > 0 else "−I", "CP"), color)
    else:
        line(q, (x, 307), (end, 307), color, 1.18, "Matched currents cancel")
        label(q, mid + 34, 298, sub("i", "CP") + [(" = 0", 0)], color)
    q = group(g, "Incremental tuning voltage")
    dashed(q, (x, 336), (end, 336), GREY, 0.48)
    tvalues = sorted({*(x + j / 2 for j in range(285)), early, late})
    pts = [
        (t, 336 - sign * 12 * (_step(t - early) - _step(t - late)) / _step(SKEW)) for t in tvalues
    ]
    path(q, pts, color, 1.2, "Filter response")
    arrow(q, (x, 355), (end, 355), INK, 0.71, 3.8)
    label(q, end, 362, "t")
    msg = sub("Q", "CP") + (
        [(" = 0", 0)] if not sign else sub(" = +I" if sign > 0 else " = −I", "CP") + [(" |Δt|", 0)]
    )
    label(q, x + 71, 365, msg, color, 8.4)


def pll():
    """Create a grouped native PLL schematic with three timing windows."""
    prs, root = canvas(375)
    _pfd(root)
    _pump(root)
    _filter(root)
    _ring(root)
    g = group(root, "Timing for equal source and sink currents")
    for y, txt, color in [
        (224, "REF", INK),
        (243, "FB", INK),
        (262, "UP", ORANGE),
        (281, "DN", BLUE),
        (307, sub("i", "CP"), INK),
        (336, sub("Δv", "CTRL"), INK),
    ]:
        label(g, 20, y, txt, color, 8.4)
    for i in range(3):
        _comparison(g, i)
    return finish_deck(prs)


if __name__ == "__main__":
    pll().save("pll.pptx")
