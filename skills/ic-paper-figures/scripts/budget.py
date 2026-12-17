"""Matched power and area pies with grouped native sectors and direct labels.

Values are synthetic for an illustrative SAR ADC. Units are microwatts and
square micrometres. Account for each shared block once.
"""

import csv
import math
from draw_examples import rgb
from colors import STACK
from symbols import INK, WHITE, canvas, group, line, label, path

# Block, active supply power in µW, active area in µm².
BUDGET = (
    ("CDAC", 175, 33500),
    ("Reference", 295, 14500),
    ("SAR logic", 157, 16500),
    ("Comparator", 116, 11200),
    ("Clock", 77, 8300),
)
FILLS = (STACK[4], STACK[3], STACK[1], STACK[0], STACK[2])


def shares(values):
    if len(values) != 5 or not all(math.isfinite(v) and v > 0 for v in values):
        raise ValueError("provide five positive finite contributions")
    return [v / sum(values) for v in values]


def _pie(panel, cx, rows, column):
    amounts = [r[column] for r in rows]
    fractions = shares(amounts)
    if min(fractions) < 0.078 or max(fractions) > 0.47:
        raise ValueError("move small-sector percentages outside or adapt callout positions")
    cy = 77
    radius = 55
    start = -math.pi * sum(fractions[:2])
    for (name, *_), val, f, c in zip(rows, amounts, fractions, FILLS):
        stop = start + math.tau * f
        mid = (start + stop) / 2
        q = group(panel, name)

        def point(r, theta):
            return cx + r * math.cos(theta), cy + r * math.sin(theta)

        n = math.ceil(240 * f)
        arc = [point(radius, start + (stop - start) * i / n) for i in range(n + 1)]
        sector = path(q, [(cx, cy), *arc], WHITE, 0.71, name, True)
        sector.fill.fore_color.rgb = rgb(c)
        d = radius * (0.71 if f < 0.115 else 0.60 if f < 0.25 else 0.54)
        label(q, *point(d, mid), f"{100 * f:.1f}%", WHITE if c == STACK[4] else INK)
        sx = 1 if math.cos(mid) > 0 else -1
        # A short radial segment and a horizontal landing. Keep labels outside.
        p0 = point(radius - 2, mid)
        p1 = point(radius + 5, mid)
        x = cx + sx * 68
        line(q, p0, p1, INK, 0.58, "Leader")
        line(q, p1, (x, p1[1]), INK, 0.58, "Landing")
        ty = p1[1]
        label(q, cx + sx * 96, ty - 5, name)
        units = "µW" if column == 1 else "µm²"
        label(q, cx + sx * 96, ty + 5, f"{val:,} {units}", size=7.1)
        start = stop
    title = (
        f"(a)  Power at 32 MS/s   ({sum(amounts):,} µW)"
        if column == 1
        else f"(b)  Active area   ({sum(amounts) / 1e6:.3f} mm²)"
    )
    label(panel, cx, 148, title, size=8.5)


def budget(rows=BUDGET):
    prs, g = canvas(159)
    for x, j, title in [(125, 1, "Power"), (378, 2, "Area")]:
        _pie(group(g, title), x, rows, j)
    return prs


def table(folder):
    with (folder / "budget.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("block", "power_uW", "area_um2"))
        writer.writerows(BUDGET)
