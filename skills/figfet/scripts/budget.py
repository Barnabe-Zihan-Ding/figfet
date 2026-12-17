"""Matched power and area pies with grouped native sectors and direct labels.

Values are synthetic for an illustrative SAR ADC. Units are microwatts and
square micrometres. Account for each shared block once.
"""

import csv
import math
from draw_examples import rgb
from colors import DATA
from plot_grid import draw_grid, reserve
from symbols import INK, WHITE, canvas, group, line, label, path, circle

# Block, active supply power in µW, active area in µm².
BUDGET = (
    ("CDAC", 175, 33500),
    ("Reference", 295, 14500),
    ("SAR logic", 157, 16500),
    ("Comparator", 116, 11200),
    ("Clock", 77, 8300),
)
DARK, MID, LIGHT, PEACH = [v[1:] for v in DATA["raster_samples"]["loss_composition"]]
FILLS = (DARK, "EA700D", MID, PEACH, LIGHT)


def shares(values):
    if len(values) != 5 or not all(math.isfinite(v) and v > 0 for v in values):
        raise ValueError("provide five positive finite contributions")
    return [v / sum(values) for v in values]


def _pie(panel, cx, rows, column):
    amounts = [r[column] for r in rows]
    fractions = shares(amounts)
    if min(fractions) < 0.078 or max(fractions) > 0.47:
        raise ValueError("move small-sector percentages outside or adapt callout positions")
    cy = 83
    radius = 56
    start = -math.pi * sum(fractions[:2])
    for (name, *_), val, f, c in zip(rows, amounts, fractions, FILLS):
        stop = start + math.tau * f
        mid = (start + stop) / 2
        q = group(panel, name)

        def point(r, theta):
            return cx + r * math.cos(theta), cy + r * math.sin(theta)

        n = math.ceil(240 * f)
        arc = [point(radius, start + (stop - start) * i / n) for i in range(n + 1)]
        inner = [point(28, start + (stop - start) * i / n) for i in range(n, -1, -1)]
        sector = path(q, [*inner, *arc], WHITE, 0.86, name, True)
        sector.fill.fore_color.rgb = rgb(c)
        d = 42
        label(q, *point(d, mid), f"{100 * f:.1f}%", WHITE if c == DARK else INK)
        sx = 1 if math.cos(mid) > 0 else -1
        # A short radial segment and a horizontal landing. Keep labels outside.
        p0 = point(radius - 2, mid)
        p1 = point(radius + 5, mid)
        x = cx + sx * 68
        line(q, p0, p1, INK, 0.58, "Leader")
        circle(q, *p0, 1.22, INK, INK, "Leader dot")
        line(q, p1, (x, p1[1]), INK, 0.58, "Landing")
        ty = p1[1]
        label(q, cx + sx * 96, ty - 5, name, DARK if name == "CDAC" else INK)
        units = "µW" if column == 1 else "µm²"
        label(q, cx + sx * 96, ty + 5, f"{val:,} {units}", size=7.1)
        start = stop
    label(
        panel,
        cx,
        cy - 6,
        str(sum(amounts)) if column == 1 else f"{sum(amounts) / 1e6:.3f}",
        size=8.5,
    )
    label(panel, cx, cy + 6, "µW" if column == 1 else "mm²")
    label(panel, cx, 8, "(a)  Power at 32 MS/s" if column == 1 else "(b)  Active area", size=8.5)


def _gap(q, rows):
    pw, ar = [shares([r[j] for r in rows]) for j in (1, 2)]
    label(q, 249, 171, "(c)  Share of the total power and active area", size=8.5)
    label(q, 450, 186, "Power − area")
    label(q, 450, 196, "(percentage points)", size=7.1)
    # Put the key in a free part of a row. For a different budget, leave a
    # final row inside the scale if all five dumbbells occupy the right edge.
    key_y = next((204 + 15 * j for j in reversed(range(5)) if max(pw[j], ar[j]) < 0.24), 282)
    bottom = max(273, key_y + 9)
    axis = range(0, 41, 5)
    draw_grid(q, (92, 195, 400, bottom), [97 + 7.45 * v for v in axis], [])
    path(q, [(92, 195), (400, 195), (400, bottom), (92, bottom), (92, 195)], INK, 0.76, "Axes")
    reserve(q, 337, key_y, 104, 14, legend=True)
    for v in axis:
        x = 97 + 7.45 * v
        label(q, x, 186, str(v) + "%", size=7.1)
    for j, (a, b) in enumerate(zip(pw, ar)):
        y = 204 + 15 * j
        u = 97 + 745 * a
        v = 97 + 745 * b
        c = FILLS[j]
        label(q, 55, y, rows[j][0])
        dy = 3.25 if abs(u - v) < 7.0 else 0
        line(q, (v, y + dy), (u, y - dy), c, 1.85, "Difference")
        circle(q, v, y + dy, 3.1, WHITE, INK, "Area")
        circle(q, u, y - dy, 3.1, c, INK, "Power")
        label(q, 449, y, f"{100 * (a - b):+.1f}".replace("-", "−"), c if j < 2 else INK)
    for x, dx, t, c in [(294, 18, "Power", INK), (336, 27, "Active area", WHITE)]:
        circle(q, x, key_y, 3, c, INK, "Legend marker")
        label(q, x + dx, key_y, t)


def budget(rows=BUDGET):
    prs, g = canvas(294)
    for x, j, title in [(125, 1, "Power"), (378, 2, "Area")]:
        _pie(group(g, title), x, rows, j)
    _gap(group(g, "Share comparison"), rows)
    return prs


def table(folder):
    with (folder / "budget.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("block", "power_uW", "area_um2"))
        writer.writerows(BUDGET)
