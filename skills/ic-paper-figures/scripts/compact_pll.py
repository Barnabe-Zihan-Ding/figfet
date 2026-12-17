"""Narrow versions of the two PLL panels at the original print type scale.

The single-column signal path folds after the passive filter. The timing
comparison maps all three windows to the same shorter horizontal axis and
evaluates the response in the full-size model's time units. No group or
type is rescaled. See pll.py for electrical assumptions.
"""

from pll import GREEN, RESET, SKEW, _pfd, _pulse, _step
from symbols import (
    BLUE,
    ORANGE,
    INK,
    GREY,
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


def _pump_and_filter(root):
    g = group(root, "Bidirectional charge pump")
    line(g, (177, 14), (189, 14), INK, 1.45, "Supply rail")
    label(g, 183, 6, sub("V", "DD"))
    label(g, 157, 85, "CP", size=8.4)
    for s, name, c in [(-1, "UP", ORANGE), (1, "DN", BLUE)]:
        q = group(g, name + " current")
        y = 85 + s * 57
        source(q, 183, y)
        label(q, 203 if s < 0 else 163, y, sub("I", "CP"))
        switch(q, 183, 85 + s * 34, vertical=True, c=c)
        for a, b in [(71, 67), (47, 42), (26, 0)]:
            line(q, (183, 85 + s * a), (183, 85 + s * b))
        pts = [(195, 85 + s * 37), (195, 85 + s * 9), (211, 85 + s * 9)]
        signal_path(q, pts if s < 0 else pts[::-1], c)
    ground(g, 183, 156)
    dot(g, 183, 85)
    line(g, (183, 85), (249, 85))
    annotate(g, (196, 85), (211, 85), "current")
    label(g, 205, 65, sub("i", "CP"))
    q = group(root, "Passive loop filter")
    for x, y in [(214, 137), (239, 119)]:
        dot(q, x, 85)
        if x == 214:
            line(q, (x, 85), (x, 95))
            resistor(q, x, 108)
            label(q, x - 11, 108, sub("R", "Z"))
            line(q, (x, 121), (x, y - 2.6))
        else:
            line(q, (x, 85), (x, y - 2.6))
        cap(q, x, y)
        label(q, x - 11, y, sub("C", "Z" if x == 214 else "P"))
        line(q, (x, y + 2.6), (x, 156))
        ground(q, x, 156)
    label(q, 234, 75, sub("v", "CTRL"), size=8.4)


def _characteristic(root):
    q = group(root, "Charge per comparison")
    label(q, 65, 195, sub("Q", "CP") + sub(" = I", "CP") + [(" Δt", 0)])
    arrow(q, (29, 229), (101, 229), INK, 0.72, 3.7)
    arrow(q, (65, 249), (65, 208), INK, 0.72, 3.7)
    for sign, c in [(1, ORANGE), (-1, BLUE)]:
        line(q, (65, 229), (65 + sign * 30, 229 - sign * 17), c, 1.38, "Charge characteristic")
    label(q, 52, 213, sub("Q", "CP"))
    label(q, 94, 238, "Δt")
    label(q, 65, 265, sub("Δt = t", "FB") + sub(" − t", "REF"))


def _ring_and_return(root):
    g = group(root, "Three-stage voltage-controlled ring oscillator")
    block(g, 108, 177, 122, 103, c="969696", dash=True)
    label(g, 169, 188, "Ring VCO", size=8.4)
    route(g, [(249, 85), (249, 202), (127, 202)])
    for idx, x in enumerate((121, 154, 187)):
        q = group(g, "Inverting delay stage " + str(idx + 1))
        if idx:
            dot(q, x + 6, 202)
        arrow(q, (x + 6, 202), (x + 6, 228.6), INK, 0.78, 4)
        path(
            q, [(x, 225), (x + 20, 237), (x, 249), (x, 225)], INK, 1.23, "Tunable inverting delay"
        )
        circle(q, x + 22.1, 237, 2.05, WHITE, INK, "Inverting output")
        line(q, (x + 24.15, 237), (x + 33 if idx < 2 else 250, 237))
    route(g, [(220, 237), (220, 258), (114, 258), (114, 237), (121, 237)])
    dot(g, 220, 237)
    annotate(g, (177, 258), (160, 258), "flow")
    label(
        g, 169, 270, sub("K", "VCO") + sub(" = df", "OUT") + sub(" / dv", "CTRL") + [(" > 0", 0)]
    )
    circle(g, 250, 237)
    label(g, 243, 227, sub("f", "OUT"))
    dot(g, 239, 237)
    q = group(root, "Integer-N feedback")
    line(q, (239, 237), (239, 302))
    arrow(q, (239, 302), (149, 302), INK, 0.8, 4.6)
    block(q, 109, 292, 40, 20, "÷ N", size=8.5)
    route(q, [(109, 302), (19, 302), (19, 175)])
    annotate(q, (88, 302), (64, 302), "flow")
    annotate(q, (19, 154), (19, 131), "flow")
    label(q, 65, 291, sub("f", "FB") + sub(" = f", "OUT") + [(" / N", 0)])
    label(q, 193, 291, sub("At lock  f", "OUT") + sub(" = Nf", "REF"))


def pll_loop():
    """A folded full loop with a single shared tuning net."""
    deck, layers = canvas(318, 258)
    g = group(layers, "Complete frequency loop")
    _pfd(g)
    _pump_and_filter(g)
    _characteristic(g)
    _ring_and_return(g)
    return finish_deck(deck)


def _window(root, index):
    sign = 1 - index
    title = ("REF leads", "Edges aligned", "FB leads")[index]
    c = (ORANGE, GREEN, BLUE)[index]
    g = group(root, title)
    x = 38 + 73 * index
    width = 65
    scale = width / 142
    end = x + width
    ref, fb = 54 - sign * SKEW / 2, 54 + sign * SKEW / 2
    early, late = sorted((ref, fb))
    reset = late + RESET

    def u(t):
        return x + scale * t

    q = group(g, "Edge separation and reset delay")
    label(q, x + width / 2, 9, title, c, size=8.4)
    for a, b, tint, name in [
        (early, late, "FFF1E3" if sign > 0 else "EAEAFC", "Net charge"),
        (late, reset, "EDEDED", "Reset overlap"),
    ]:
        if a < b:
            path(q, [(u(a), 23), (u(b), 23), (u(b), 167), (u(a), 167)], tint, 0.01, name, True)
    for t in sorted({early, late, reset}):
        dashed(q, (u(t), 23), (u(t), 167), "A0A0A0", 0.45)
    a, b = (early, late) if sign else (late, reset)
    arrow(q, (u(a), 23), (u(b), 23), w=0.6, head=3.3 if sign else 2, both=True)
    label(q, u(reset) + 11, 23, "|Δt|" if sign else sub("t", "R"))
    q = group(g, "Clock and pump commands")
    _pulse(q, x, end, 42, u(ref), u(ref + 60), INK, "Reference")
    _pulse(q, x, end, 61, u(fb), u(fb + 60), INK, "Feedback")
    _pulse(q, x, end, 80, u(ref), u(reset), ORANGE, "UP")
    _pulse(q, x, end, 99, u(fb), u(reset), BLUE, "DN")
    q = group(g, "Signed net pump current")
    if sign:
        dashed(q, (x, 121), (end, 121), GREY, 0.48)
        _pulse(q, x, end, 121, u(early), u(late), c, "Net current", sign * 11)
        label(q, end - 11, 121 - sign * 11, sub("+I" if sign > 0 else "−I", "CP"), c)
    else:
        line(q, (x, 121), (end, 121), c, 1.18, "Matched currents cancel")
        label(q, end - 15, 112, sub("i", "CP") + [(" = 0", 0)], c)
    q = group(g, "Incremental tuning voltage")
    dashed(q, (x, 151), (end, 151), GREY, 0.48)
    pts = [
        (u(i / 2), 151 - sign * 12 * (_step(i / 2 - early) - _step(i / 2 - late)) / _step(SKEW))
        for i in range(285)
    ]
    path(q, pts, c, 1.2, "Filter response")
    arrow(q, (x, 172), (end, 172), INK, 0.71, 3.8)
    label(q, end, 178, "t")
    msg = sub("Q", "CP") + (
        [(" = 0", 0)] if not sign else sub(" = +I" if sign > 0 else " = −I", "CP") + [(" |Δt|", 0)]
    )
    label(q, x + width / 2, 186, msg, c)


def pll_timing():
    """Three matched phase detectors' comparison windows at one time scale."""
    deck, layers = canvas(195, 258)
    g = group(layers, "Three comparisons with matched source and sink currents")
    for y, txt, c in [
        (37, "REF", INK),
        (56, "FB", INK),
        (75, "UP", ORANGE),
        (94, "DN", BLUE),
        (121, sub("i", "CP"), INK),
        (151, sub("Δv", "CTRL"), INK),
    ]:
        label(g, 18, y, txt, c, size=8.4)
    for i in range(3):
        _window(g, i)
    return finish_deck(deck)
