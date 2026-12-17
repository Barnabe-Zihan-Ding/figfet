"""Editable settling surface and current selection for a synthetic unity-gain OTA.

With error e > 0, C_L de/dt = -min(I_B, gm e). A 500 mV step first
slews and then settles exponentially. Assume symmetric current limiting,
gm = 500 µS at 100 µA with square-root scaling, and no other poles or
static error. Axes use µA, pF and ns. The surface and slices share one model.
"""

import math

from colors import DATA
from draw_examples import rgb, unit
from plot_grid import draw_grid, reserve
from symbols import (
    INK,
    GRID,
    WHITE,
    GREY,
    BLUE,
    canvas,
    group,
    label,
    sub,
    circle,
    line,
    path,
    dashed,
)

STEP = 0.5
ERROR = STEP * 0.001
LIMIT = 60.0
CURRENTS = (50, 60, 75, 90, 100, 125, 150, 175, 200, 225, 250)
LOADS = tuple(i / 2 for i in range(4, 13))
# Low to high, sampled from the reference's rasterized purple scale.
SHADES = tuple(c[1:] for c in DATA["raster_samples"]["settling_surface"])
MESH = "503B66"
ORANGE, VIOLET, RED = (v[1:] for v in DATA["raster_samples"]["operating_points"])


def settling_time(current, load):
    """Return time to reach 0.1% of the initial step, in ns."""
    if not all(math.isfinite(t) and t > 0 for t in (current, load)):
        raise ValueError("Use positive finite current and capacitance")
    gm = 500 * math.sqrt(current / 100)
    crossover = min(STEP, max(ERROR, current / gm))
    return 1000 * load * ((STEP - crossover) / current + math.log(crossover / ERROR) / gm)


def minimum_current(load, limit=LIMIT):
    """Invert the monotone time law for a positive load and time budget."""
    if not math.isfinite(limit) or limit <= 0:
        raise ValueError("Use a positive finite time budget")
    lo, hi = 0.0, 250.0
    while settling_time(hi, load) > limit:
        hi *= 2
    for _ in range(64):
        mid = (lo + hi) / 2
        if settling_time(mid, load) > limit:
            lo = mid
        else:
            hi = mid
    return hi


def _shade(t):
    v = t * (len(SHADES) - 1) / 150
    i = min(int(v), len(SHADES) - 2)
    a, b = (bytes.fromhex(s) for s in SHADES[i : i + 2])
    return bytes(round(x + (y - x) * (v - i)) for x, y in zip(a, b)).hex().upper()


def _surface(parent):
    g = group(parent, "Current and load sweep")
    label(g, 127, 9, "(a)  0.1% settling time for a 0.5 V step", size=8.5)

    def project(i, c, t=0):
        u, v = (250 - i) / 200, (c - 2) / 4
        return (127 + 88 * (v - u), 157 - 35 * (u + v) - 0.43 * t)

    def at(i, c):
        return project(i, c, settling_time(i, c))

    grid = group(g, "Projection axes")
    for f in range(5):
        i, c = 50 + f * 50, 2 + f
        for pts in (
            [project(i, 2), project(i, 6), project(i, 6, 150)],
            [project(250, c), project(50, c), project(50, c, 150)],
        ):
            path(grid, pts, GRID, 0.4, "Projection grid")
        x, y = project(i, 2)
        line(grid, (x, y), (x - 2, y + 1))
        label(grid, x - 10, y + (9 if f == 0 else 5), str(i), size=7.1)
        x, y = project(250, c)
        line(grid, (x, y), (x + 2, y + 1))
        label(grid, x + 8, y + 5, str(c), size=7.1)
    for t in range(0, 151, 30):
        path(
            grid,
            [project(50, 2, t), project(50, 6, t), project(250, 6, t)],
            "BFBFBF",
            0.43,
            "Time grid",
        )
        x, y = project(50, 2, t)
        line(grid, (x - 2, y), (x, y))
        label(grid, x - 12, y, str(t), size=7.1)
    path(
        grid,
        [project(50, 2, 150), project(50, 2), project(250, 2), project(250, 6)],
        INK,
        0.83,
        "Axes",
    )
    label(grid, 9, 89, "Settling time (ns)").rotation = 270
    label(grid, 67, 157, sub("Bias current I", "B") + [(" (µA)", 0)]).rotation = 21.7
    label(grid, 187, 157, sub("Load C", "L") + [(" (pF)", 0)]).rotation = -21.7

    # Every data sample owns a vertex. Render adjacent cells as native polygons.
    faces = group(g, "Settling time in ns")
    for i, j in zip(CURRENTS, CURRENTS[1:]):
        for a, b in zip(LOADS, LOADS[1:]):
            corners = [(i, a), (i, b), (j, b), (j, a)]
            mean = sum(settling_time(*p) for p in corners) / 4
            obj = path(faces, [at(*p) for p in corners], MESH, 0.37, f"{mean:.2f} ns", True)
            obj.fill.fore_color.rgb = rgb(_shade(mean))
    samples = group(g, "Sweep samples")
    for i in CURRENTS:
        for c in LOADS:
            pt = circle(samples, *at(i, c), 1.24, WHITE, MESH, f"{i} µA, {c:g} pF")
            pt.line.width = unit(0.5)
    key = group(g, "Time scale")
    label(key, 233, 31, "ns")
    for j in range(60):
        y = 147 - 1.8 * j
        path(
            key,
            [(228, y), (234, y), (234, y - 1.8), (228, y - 1.8)],
            _shade(2.5 * (j + 0.5)),
            0.2,
            "Interval",
            True,
        )
    path(
        key,
        [(228, 147), (234, 147), (234, 39), (228, 39), (228, 147)],
        INK,
        0.52,
        "Scale",
    )
    for t in range(0, 151, 30):
        y = 147 - 0.72 * t
        line(key, (234, y), (236, y), INK, 0.52)
        label(key, 244, y, str(t), size=7.1)


def _slices(parent):
    g = group(parent, "Current selection at fixed load")
    label(g, 392, 9, f"(b)  Minimum bias current for {LIMIT:g} ns settling", size=8.5)

    def xy(i, t):
        return 293 + (i - 50), 154 - 0.86 * t

    draw_grid(
        g,
        (293, 25, 493, 154),
        [xy(i, 0)[0] for i in range(50, 251, 50)],
        [xy(50, t)[1] for t in range(0, 151, 30)],
    )
    for i in range(50, 251, 25):
        x, y = xy(i, 0)
        if i % 50 == 0:
            label(g, x, 164, str(i), size=7.1)
    for t in range(0, 151, 30):
        x, y = xy(50, t)
        label(g, 282, y, str(t), size=7.1)
    label(g, 266, 89, "Settling time (ns)").rotation = 270
    label(g, 393, 177, sub("Bias current I", "B") + [(" (µA)", 0)])
    path(g, [(293, 25), (493, 25), (493, 154), (293, 154), (293, 25)], INK, 0.96, "Frame")
    modes = [(6, VIOLET), (4, RED), (3, ORANGE)]
    reserve(g, 421, 46.5, 74, 37, legend=True)
    reserve(g, 473, 91, 29)
    reserve(g, 389, 146, 42)
    for c, _ in modes:
        reserve(g, xy(minimum_current(c), LIMIT)[0], 147, 23)
    for n, (c, col) in enumerate(modes):
        q = group(g, f"Load {c} pF")

        def marker(x, y):
            pts = [
                [(x, y - 1.85), (x + 1.85, y), (x, y + 1.85), (x - 1.85, y)],
                [(x, y - 2), (x + 1.85, y + 1.4), (x - 1.85, y + 1.4)],
                [
                    (x - 1.4, y - 1.4),
                    (x + 1.4, y - 1.4),
                    (x + 1.4, y + 1.4),
                    (x - 1.4, y + 1.4),
                ],
            ]
            path(q, pts[n], col, 0.18, "Load point", True)

        path(q, [xy(i, settling_time(i, c)) for i in range(50, 251)], col, 0.99, "Model")
        for i in CURRENTS[1:-1]:
            marker(*xy(i, settling_time(i, c)))
        y = 36 + n * 11
        line(q, (392, y), (411, y), col, 0.99)
        marker(401.5, y)
        label(q, 434, y, sub("C", "L") + [(f" = {c} pF", 0)])
        i = minimum_current(c)
        x, y = xy(i, LIMIT)
        dashed(q, (x, y), (x, 140), GREY, 0.65)
        label(q, x, 147, f"{i:.1f}", col)
    rule = group(g, "Settling constraint")
    dashed(rule, xy(50, LIMIT), xy(250, LIMIT), BLUE, 1.52)
    for c, col in modes:
        circle(rule, *xy(minimum_current(c), LIMIT), 2, WHITE, col, "Constraint crossing")
    label(rule, 473, 91, f"{LIMIT:g} ns", BLUE)
    label(rule, 389, 146, sub("I", "B,min") + [(" (µA)", 0)])


def design_map():
    """One analytical OTA model shown as a response surface and three slices."""
    prs, g = canvas(186)
    _surface(g)
    _slices(g)
    return prs
