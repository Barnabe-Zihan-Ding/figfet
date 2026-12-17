"""Analytic bandgap curvature and a seeded offset ensemble at the TT point.

All voltages are in mV. Nominal process curves and mismatch samples are separate
examples. Limit counts describe the displayed random sample, not production yield.
"""

import math
import random
import statistics
from colors import DATA
from plot_grid import draw_grid, reserve
from symbols import (
    BLUE,
    GREY,
    ORANGE,
    RED,
    INK,
    WHITE,
    canvas,
    group,
    arrow,
    label,
    block,
    sub,
    path,
    circle,
    dashed,
)

# V(25 °C), vertex temperature (°C), parabolic coefficient (mV/°C²).
CORNERS = {
    "SS": (1203.65, 35, 0.00018),
    "TT": (1200.0, 50, 0.00024),
    "FF": (1196.9, 40, 0.00029),
}
TEMPS = range(-40, 126)
LIMITS = (1196, 1204)
LOW = 1194
HIGH = 1206
NBINS = 30
BIN_WIDTH = (HIGH - LOW) / NBINS


def reference(corner, temp):
    """Nominal voltage at the selected process corner, in mV."""
    base, vertex, curvature = CORNERS[corner]
    return base + curvature * ((25 - vertex) ** 2 - (temp - vertex) ** 2)


def drift(corner):
    """Return the full-range excursion in mV and the box TC in ppm/°C."""
    levels = [reference(corner, t) for t in TEMPS]
    excursion = max(levels) - min(levels)
    return excursion, 1e6 * excursion / (reference(corner, 25) * (TEMPS[-1] - TEMPS[0]))


def mismatch(seed=427, n=1000):
    """Illustrative 1.45 mV rms offset at 25 °C and typical process."""
    rng = random.Random(seed)
    return [rng.gauss(reference("TT", 25), 1.45) for _ in range(n)]


def counts(values):
    """Count in equal-width bins, failing on any sample outside the plotted range."""
    bins = [0] * NBINS
    for value in values:
        if not LOW <= value < HIGH:
            raise ValueError("extend the histogram limits to retain the entire ensemble")
        bins[math.floor((value - LOW) / BIN_WIDTH)] += 1
    return bins


def _frame(g, x0, x1, title, xlabel, ylabel, xlim, ylim, xticks, yticks):
    y0, y1 = 21, 151

    def xy(x, y):
        return (
            x0 + (x - xlim[0]) * (x1 - x0) / (xlim[1] - xlim[0]),
            y1 - (y - ylim[0]) * (y1 - y0) / (ylim[1] - ylim[0]),
        )

    label(g, (x0 + x1) / 2, 9, title, size=8.4)
    draw_grid(
        g,
        (x0, y0, x1, y1),
        [xy(a, 0)[0] for a in xticks],
        [xy(0, b)[1] for b in yticks],
    )
    for x in xticks:
        u, _ = xy(x, 0)
        label(g, u, y1 + 9, str(x).replace("-", "−"), size=7.1)
    for y in yticks:
        _, v = xy(0, y)
        label(g, x0 - 13, v, str(y), size=7.1)
    path(g, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], INK, 0.96, "Frame")
    label(g, (x0 + x1) / 2, 174, xlabel)
    g_label = label(g, x0 - 30, (y0 + y1) / 2, ylabel)
    g_label.rotation = 270
    return xy


def _temperature(g):
    q = group(g, "Temperature sweep")
    xy = _frame(
        q,
        38,
        242,
        "(a)  Temperature drift across process corners",
        "Temperature (°C)",
        sub("V", "REF") + [(" (mV)", 0)],
        (-40, 125),
        (LOW, HIGH),
        [-40, 0, 25, 50, 75, 100, 125],
        range(LOW, HIGH + 1, 2),
    )
    for baseline in (33, 72, 138):
        reserve(q, 137, baseline, 91)
    reserve(q, 174, 98, 40)
    for name, c, y in [("SS", ORANGE, 33), ("TT", BLUE, 72), ("FF", GREY, 138)]:
        series = group(q, name)
        pts = [xy(t, reference(name, t)) for t in TEMPS]
        path(series, pts, c, 1.02, name)
        for u, v in pts[::15]:
            if name == "SS":
                block(series, u - 1.5, v - 1.5, 3, 3, c=c, fill=WHITE)
            elif name == "TT":
                circle(series, u, v, 1.75, WHITE, c, "Nominal")
            else:
                path(
                    series,
                    [(u - 1.9, v + 1.4), (u, v - 2.1), (u + 1.9, v + 1.4)],
                    c,
                    0.4,
                    "Fast",
                    True,
                )
        _, tc = drift(name)
        label(series, 137, y, f"{name}    TC = {tc:.2f} ppm/°C", c)
    swing, _ = drift("TT")
    nominal = [(t, reference("TT", t)) for t in TEMPS]
    up = xy(*max(nominal, key=lambda p: p[1]))
    left = xy(*min(nominal, key=lambda p: p[1]))
    dashed(q, (left[0] + 2, left[1]), (up[0] + 3, left[1]), INK)
    arrow(q, (up[0], up[1] + 2.5), (up[0], left[1]), INK, 0.65, 3.3, True)
    label(q, 174, 98, f"{swing:.3f} mV", BLUE)


def _histogram(g):
    q = group(g, "Monte Carlo")
    values = mismatch()
    hist = counts(values)
    xy = _frame(
        q,
        287,
        491,
        f"(b)  Monte Carlo at 25 °C (TT, N = {len(values)})",
        sub("V", "REF") + [(" (mV)", 0)],
        "Count",
        (LOW, HIGH),
        (0, 160),
        range(LOW, HIGH + 1, 2),
        range(0, 161, 40),
    )
    reserve(q, 389, 36, 149, 19)
    for edge, sign in zip(LIMITS, (-1, 1)):
        reserve(q, xy(edge + sign * BIN_WIDTH / 2, 0)[0] + sign * 14, 117, 31)
    light = DATA["raster_samples"]["loss_composition"][2][1:]
    for j, total in enumerate(hist):
        if not total:
            continue
        a = LOW + j * BIN_WIDTH
        b = LOW + (j + 1) * BIN_WIDTH
        x, y = xy(a, total)
        u, v = xy(b, 0)
        inside = LIMITS[0] <= a and b <= LIMITS[1]
        block(
            q,
            x,
            y,
            u - x,
            v - y,
            c=BLUE if inside else RED,
            fill=light if inside else RED,
        )
    for edge in LIMITS:
        dashed(q, xy(edge, 0), xy(edge, 141), RED, 0.7)
    label(q, 351, 31, f"μ = {statistics.mean(values):.2f} mV")
    label(q, 429, 31, f"σ = {statistics.stdev(values):.2f} mV")
    inside_count = sum(LIMITS[0] <= u <= LIMITS[1] for u in values)
    arrow(q, xy(LIMITS[0], 127), xy(LIMITS[1], 127), RED, 0.67, 3.8, True)
    label(
        q,
        389,
        41,
        f"{inside_count} samples within ±{(LIMITS[1] - LIMITS[0]) / 2:g} mV",
        RED,
    )
    for edge, sign in zip(LIMITS, (-1, 1)):
        offset = sign * 14
        n = sum((v - edge) * sign > 0 for v in values)
        midpoint = edge + sign * BIN_WIDTH / 2
        x, y = xy(midpoint, hist[math.floor((midpoint - LOW) / BIN_WIDTH)])
        arrow(q, (x + offset, 125), (x, y - 2), RED, 0.64, 3.3)
        label(q, x + offset, 117, f"{n} runs", RED, 7.1)


def variation():
    """Temperature coefficient and Monte Carlo panels for a 1.2 V reference."""
    prs, g = canvas(184)
    _temperature(g)
    _histogram(g)
    return prs
