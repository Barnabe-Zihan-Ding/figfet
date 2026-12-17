"""Editable, analytical traces of a Schmitt-trigger RC relaxation oscillator.

The output charges a grounded capacitor through R. At 2VDD/3 the output
falls; at VDD/3 it rises. Enable releases an initially discharged capacitor
and forces the first high pulse. The model assumes ideal output transitions,
zero input current, zero delay, fixed thresholds and no instrument effects.
Times in microseconds, voltages in V, current into C in microamperes.
"""

import math
from colors import DATA

from symbols import INK, GRID, GREY, arrow, block, canvas, dashed, group, label, line, path, sub

# Representative RGB samples of printed raster traces, not instrument data.
PAPER = DATA["raster_samples"]["scope_paper"][0][1:]
ENABLE, CAP_V, CAP_I, CLOCK = (c[1:] for c in DATA["raster_samples"]["scope_traces"])

R_KOHM = 100.0
C_PF = 5.0
VDD = 1.2
LOW, HIGH = VDD / 3, 2 * VDD / 3
TAU = R_KOHM * C_PF / 1000
FIRST = TAU * math.log(3)
HALF = TAU * math.log(2)
PERIOD = 2 * HALF
CENTER = FIRST + 3 * PERIOD
DETAIL = (CENTER - 0.5, CENTER + 0.5)
OVERVIEW = (-0.5, 4.5)


def _segments(stop):
    """Start, end, initial capacitor voltage and drive level of each segment."""
    yield OVERVIEW[0], 0.0, 0.0, 0.0
    yield 0.0, FIRST, 0.0, VDD
    k = 0
    while FIRST + k * HALF < stop:
        yield (
            FIRST + k * HALF,
            FIRST + (k + 1) * HALF,
            LOW if k % 2 else HIGH,
            VDD if k % 2 else 0.0,
        )
        k += 1


def traces(start, stop):
    """Return (time, enable, capacitor voltage, capacitor current, clock).

    Both sides of a transition share the same time; preserving both vertices
    keeps vertical steps exact, including when zooming into an arbitrary span.
    """
    if start < OVERVIEW[0] or stop <= start:
        raise ValueError("Use a positive time span beginning at or after −0.5 µs.")
    rows = []
    for t0, t1, v0, drive in _segments(stop):
        a, b = max(t0, start), min(t1, stop)
        if a >= b:
            continue
        nodes = (
            [a]
            + [t0 + (t1 - t0) * k / 40 for k in range(1, 40) if a < t0 + (t1 - t0) * k / 40 < b]
            + [b]
        )
        for t in nodes:
            v = drive + (v0 - drive) * math.exp(-(t - t0) / TAU)
            rows.append((t, VDD if t0 >= 0 else 0.0, v, (drive - v) * 1000 / R_KOHM, drive))
    return rows


def _grid(g, left, right):
    block(g, left, 19, right - left, 184, fill=PAPER)
    for i in range(1, 10):
        x = left + (right - left) * i / 10
        line(g, (x, 19.5), (x, 202.5), GRID, 0.36, "Time grid")
    for i in range(1, 8):
        y = 19 + i * 23
        line(g, (left + 0.5, y), (right - 0.5, y), GRID, 0.36, "Vertical grid")


def _panel(g, detail):
    left, right = (319, 499) if detail else (39, 269)
    start, stop = DETAIL if detail else OVERVIEW
    title = "(b)  Steady-state detail" if detail else "(a)  RC oscillator start-up"
    label(g, left + (right - left) / 2, 8, title, size=8.4)
    _grid(group(g, "Channel grid"), left, right)

    def x(t):
        return left + (right - left) * (t - start) / (stop - start)

    def vc(v):
        return 74 - (v - LOW) * 42 / (HIGH - LOW) if detail else 104 - v * 48

    def ic(i):
        return 112 - i * 2.85 if detail else 134 - i * 1.67

    def clk(v):
        return 178 - v * (25 if detail else 18) / VDD

    guides = group(g, "Switching instants")
    if detail:
        for t, v in ((CENTER - HALF, LOW), (CENTER, HIGH), (CENTER + HALF, LOW)):
            dashed(guides, (x(t), vc(v)), (x(t), clk(VDD)), GREY, 0.5)
    else:
        dashed(guides, (x(0), 52), (x(0), 158), GREY, 0.55)
    peak = (VDD - LOW if detail else VDD) * 1000 / R_KOHM
    bottom = -HIGH * 1000 / R_KOHM
    channels = [
        (2, "C", CAP_V, vc, [(HIGH, f"{HIGH:g}"), (LOW, f"{LOW:g}")]),
        (3, "C", CAP_I, ic, [(peak, f"{peak:g}"), (bottom, f"−{-bottom:g}")]),
        (4, "CLK", CLOCK, clk, [(VDD, f"{VDD:g}"), (0, "0")]),
    ]
    if not detail:
        channels.insert(
            0, (1, "EN", ENABLE, lambda v: 51 - 19 * v / VDD, [(VDD, f"{VDD:g}"), (0, "0")])
        )
    rows = traces(start, stop)
    for col, name, color, f, ticks in channels:
        layer = group(g, ("I" if col == 3 else "V") + name)
        y1, y2 = (f(value) for value, _ in ticks)
        label(layer, left - 28, (y1 + y2) / 2, sub("I" if col == 3 else "V", name))
        for value, text in ticks:
            label(layer, left - 9, f(value), text, size=7.1)
        if col == 2:
            for v in (LOW, HIGH):
                dashed(layer, (left, vc(v)), (right, vc(v)), GREY, 0.52)
        if col == 3:
            dashed(layer, (left, ic(0)), (right, ic(0)), GREY, 0.5)
        path(layer, [(x(row[0]), f(row[col])) for row in rows], color, 1.03, "Analytical response")
    annotation = group(g, "Timing readout")
    if detail:
        a, b = x(CENTER - HALF), x(CENTER + HALF)
        label(annotation, (a + b) / 2, 186, f"{PERIOD * 1000:.0f} ns")
        # The dashed boundaries coincide with successive rising edges.
        for u in (a, b):
            dashed(annotation, (u, 180), (u, 198), INK, 0.56)
        arrow(annotation, (a, 194), (b, 194), INK, 0.7, 3.85, True)
    else:
        a, b = x(0), x(FIRST)
        for u in (a, b):
            dashed(annotation, (u, 180), (u, 198), INK, 0.56)
        arrow(annotation, (a, 193), (b, 193), INK, 0.7, 3.85, True)
        label(annotation, b + 20, 193, f"{FIRST * 1000:.0f} ns")
        x1, x2 = map(x, DETAIL)
        for p, q in [
            ((x1, 24), (x2, 24)),
            ((x2, 24), (x2, 186)),
            ((x2, 186), (x1, 186)),
            ((x1, 186), (x1, 24)),
        ]:
            dashed(annotation, p, q, INK, 0.75)
        arrow(annotation, (x1, 193), (x2, 193), INK, 0.7, 3.85, True)
        label(annotation, x2 + 13, 193, "1 µs")
    label(annotation, (left + right) / 2, 212, "100 ns/div" if detail else "500 ns/div")


def scope_view():
    """Return a native PowerPoint figure of ideal start-up and a matched zoom."""
    prs, g = canvas(235)
    _panel(group(g, "Start-up"), False)
    _panel(group(g, "Steady-state detail"), True)
    arrow(g, (273, 92), (286, 92), INK, 1.85, 5.8)
    label(
        g,
        252,
        227,
        f"Analytical model     R = {R_KOHM:g} kΩ     C = {C_PF:g} pF     Voltages in V     Current in µA",
    )
    return prs
