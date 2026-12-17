#!/usr/bin/env python3
"""Editable loss comparison with one synthetic example or a component-loss CSV."""

import argparse
import csv
import math
from pptx.enum.shapes import MSO_SHAPE
from draw_examples import rgb, stroke, unit
from pathlib import Path
from plot_grid import draw_grid, reserve
from symbols import (
    INK,
    WHITE,
    group,
    canvas,
    line,
    path,
    label,
    block,
    circle,
)

# Component order deliberately differs from the scheme-level marker hues.
from colors import STACK, role, BLUE, ORANGE
from symbols import arrow, dashed, sub

TERMS = ("Conduction", "Inductor", "Control", "Gate drive", "Switching")
HUES = role("three_modes")
HEADER = (
    "mode",
    "load_mA",
    "output_V",
    "conduction_mW",
    "inductor_mW",
    "control_mW",
    "gate_mW",
    "switching_mW",
)


def synthetic():
    # An illustrative monotonic load sweep, with no claim about a real device.
    for name, r, g, sw in [
        ("Fixed A", 0.29, 2.1, 3.6),
        ("Fixed B", 0.19, 1.3, 2.2),
        ("Adaptive", 0.19, 1.3, 2.2),
    ]:
        for i in (10, 20, 40, 60, 80, 100, 150, 200, 300, 400, 500):
            rate = min(0.93, i / 180) if name == "Adaptive" else 1
            yield (
                name,
                i,
                1.2,
                r * i * i / 1000,
                0.054 * i * i / 1000,
                0.52,
                g * rate,
                sw * rate,
            )


def load_csv(file):
    with file.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        if tuple(next(reader, ())) != HEADER:
            raise ValueError("CSV header must be " + ",".join(HEADER))
        return [(row[0], *map(float, row[1:])) for row in reader if row]


def organize(rows, at):
    by = {}
    for mode, current, v, *terms in rows:
        if not 0 < len(mode.strip()) <= 10 or len(terms) != len(TERMS):
            raise ValueError("use mode names of 1–10 characters and five loss columns")
        if (
            not all(math.isfinite(x) for x in [current, v, *terms])
            or min(current, v) <= 0
            or min(terms) < 0
        ):
            raise ValueError("invalid load, output voltage or loss")
        if current in by.setdefault(mode, {}):
            raise ValueError("duplicate mode/load point")
        pout = current * v
        by[mode][current] = (100 * pout / (pout + sum(terms)), terms, v)
    if len(by) != 3 or any(at not in data or len(data) < 2 for data in by.values()):
        raise ValueError("three modes, each with at least two loads including --at, are required")
    base = next(iter(by.values()))
    for data in by.values():
        if set(data) != set(base) or any(base[i][2] != data[i][2] for i in data):
            raise ValueError("match loads and voltages before comparing modes")
    if max(sum(data[at][1]) for data in by.values()) <= 0:
        raise ValueError("all losses zero at selected load")
    return by


def _marker(q, x, y, j, color):
    if j == 0:
        block(q, x - 1.57, y - 1.57, 3.14, 3.14, c=color, fill=WHITE)
    elif j == 1:
        circle(q, x, y, 1.55, WHITE, color, "Load point")
    else:
        path(
            q,
            [(x, y - 2.1), (x - 2, y + 1.45), (x + 2, y + 1.45)],
            color,
            0.4,
            "Load point",
            True,
        )


def _rectangle(q, x, y, w, h, c, term):
    obj = q.add_shape(MSO_SHAPE.RECTANGLE, *map(unit, (x, y, w, h)))
    stroke(obj, term, c, 0.05)
    obj.line.fill.background()
    obj.fill.solid()
    obj.fill.fore_color.rgb = rgb(c)


def compare(by, at):
    """Paired effect, in percentage points and absolute power at the selected load."""
    first, _, last = by.values()
    gain = {i: last[i][0] - first[i][0] for i in first}
    totals = [sum(m[at][1]) for m in by.values()]
    return gain, totals


def losses(rows, at=100):
    by = organize(rows, at)
    gain, totals = compare(by, at)
    prs, g = canvas(231)
    q = group(g, "Efficiency vs load")
    names = list(by)
    currents = sorted(gain)
    lo, hi = math.log10(currents[0]), math.log10(currents[-1])

    def x(i):
        return 25 + 212 * (math.log10(i) - lo) / (hi - lo)

    low = min(90, 10 * math.floor(min(t[0] for d in by.values() for t in d.values()) / 10))

    def y(e):
        return 119 - (e - low) / (100 - low) * 91

    label(q, 76, 9, "(a)  Conversion efficiency", size=8.5)
    label(q, 194, 9, sub("V", "O") + [(f" = {by[names[0]][at][2]:g} V  at {at:g} mA", 0)])
    label(q, 13, 19, "η (%)", size=7.2)
    floor = min(0, math.floor(min(gain.values()) / 5) * 5)
    ceil = max(0, math.ceil(max(gain.values()) / 5) * 5)
    if ceil == floor:
        ceil += 5

    def yg(value):
        return 201 - 49 * (value - floor) / (ceil - floor)

    ticks = [at]
    for i in [currents[0], currents[-1], *currents]:
        if all(abs(x(i) - x(t)) >= 22 for t in ticks):
            ticks.append(i)
    ticks.sort()
    for top, bottom in ((28, 119), (152, 201)):
        count = 4 if top == 28 else 2
        draw_grid(
            q,
            (25, top, 237, bottom),
            [x(i) for i in ticks],
            [top + (bottom - top) * j / count for j in range(count + 1)],
            log_x=(lo, hi),
        )
        path(
            q,
            [(25, top), (237, top), (237, bottom), (25, bottom), (25, top)],
            INK,
            0.96,
            "Axes",
        )
        dashed(q, (x(at), top), (x(at), bottom), INK, 0.6)
    for j in range(5):
        e = low + j * (100 - low) / 4
        label(q, 14, y(e), f"{e:g}", size=7.1)
    # Check each interpolated segment against the legend, including the marker clearance.
    regions = [(192, 97), (119, 97), (65, 97), (192, 50), (119, 50), (65, 50)]

    def free(cx, cy):
        for d in by.values():
            points = [(x(i), y(d[i][0])) for i in currents]
            for (x1, y1), (x2, y2) in zip(points, points[1:]):
                lo = max(cx - 38, x1)
                hi = min(cx + 38, x2)
                if lo > hi:
                    continue
                a, b = sorted(y1 + (t - x1) * (y2 - y1) / (x2 - x1) for t in (lo, hi))
                if b >= cy - 19 and a <= cy + 19:
                    return False
        return True

    pos = next(((u, v) for u, v in regions if free(u, v)), None)
    if pos is None:
        raise ValueError("No clear legend area. Reflow the efficiency panel for this sweep.")
    cx, cy = pos
    reserve(q, cx, cy, 69, 33, legend=True)
    for j, (name, data) in reversed(list(enumerate(by.items()))):
        layer = group(q, name)
        pts = [(x(i), y(data[i][0])) for i in currents]
        path(layer, pts, HUES[j], 0.94, "Efficiency")
        for xx, yy in pts:
            _marker(layer, xx, yy, j, HUES[j])
        sx, sy = cx - 23, cy - 10 + j * 10
        line(layer, (sx - 8, sy), (sx + 8, sy), HUES[j], 0.9, "Key")
        _marker(layer, sx, sy, j, HUES[j])
        label(layer, sx + 34, sy, name, HUES[j], 7.45)
    # Two measured positions define the ends. Keep the leader above the traces.
    high = by[names[-1]]
    peak = max(currents, key=lambda i: high[i][0])
    px = x(peak)
    side = 1 if px < 142 else -1
    label(q, px + side * 39, 19, f"Peak  {high[peak][0]:.2f}%", BLUE, size=7.45)
    arrow(q, (px + side * 11, 19), (px, y(high[peak][0]) - 3), BLUE, 0.62, 3.2)
    q = group(g, "Efficiency difference")
    label(q, 126, 143, f"(b)  {names[2]} − {names[0]}  (percentage points)", size=8.4)
    for value in (floor, (floor + ceil) / 2, ceil):
        label(q, 13, yg(value), f"{value:g}".replace("-", "−"), size=7.1)
    for i in ticks:
        label(q, x(i), 210, f"{i:g}", size=7.1)
    if floor < 0 < ceil:
        line(q, (25, yg(0)), (237, yg(0)), INK, 0.6, "Zero")
    pts = [(x(i), yg(gain[i])) for i in currents]
    xx, yy = x(at), yg(gain[at])
    side = 1 if xx < 132 else -1
    cy = 164 if yy > 176 else 191
    reserve(q, xx + side * 41, cy, 71)
    path(q, pts, BLUE, 1, "Efficiency gain")
    for u, v in pts:
        circle(q, u, v, 1.4, WHITE, BLUE, "Gain")
    circle(q, xx, yy, 2, ORANGE, INK, "Selected operating point")
    label(
        q,
        xx + side * 41,
        cy,
        f"{gain[at]:+.2f} at {at:g} mA".replace("-", "−"),
        BLUE,
        size=7.4,
    )
    arrow(
        q,
        (xx + side * 10, cy),
        (xx + side * 1.5, yy + math.copysign(3, cy - yy)),
        INK,
        0.57,
        3.3,
    )
    label(q, 131, 223, "Load current (mA)")
    q = group(g, "Loss composition at selected current")
    label(q, 376, 9, f"(c)  Power loss at {at:g} mA", size=8.5)
    left = 312
    scale = 143 / max(totals)
    line(q, (left, 23), (left, 96), INK, 0.78, "Common zero")
    for j, (name, data) in enumerate(by.items()):
        b = group(q, name)
        yy = 33 + 26 * j
        label(b, 282, yy, name, HUES[j])
        start = left
        for term, color, value in zip(TERMS, STACK, data[at][1]):
            if value > 0:
                _rectangle(b, start, yy - 7, value * scale, 14, color, term)
                start += value * scale
        label(b, 479, yy, f"{totals[j]:.2f} mW", size=7.25)
    a, b = [left + totals[j] * scale for j in (0, 2)]
    if a - b > 12 and a >= left + 8 + totals[1] * scale:
        # End markers at each actual total. No arrow through a longer middle bar.
        for xx, yy in [(a, 41), (b, 93)]:
            dashed(q, (xx, yy), (xx, 107), INK, 0.51)
        arrow(q, (a, 104), (b, 104), INK, 0.56, 3.4, True)
    delta = totals[2] - totals[0]
    value = f"{delta:+.2f} mW".replace("-", "−")
    if totals[0]:
        value += f"  ({100 * delta / totals[0]:+.1f}%)".replace("-", "−")
    label(q, 377, 115, f"{names[2]} − {names[0]}     {value}", BLUE, 7.5)
    q = group(g, "Component values")
    line(q, (260, 128), (495, 128), INK, 0.78, "Table top")
    label(q, 303, 138, "Loss (mW)")
    for j, name in enumerate(names):
        label(q, 362 + j * 53, 138, name, HUES[j])
    line(q, (260, 148), (495, 148), INK, 0.5, "Table rule")
    for k, (term, c) in enumerate(zip(TERMS, STACK)):
        yy = 157 + k * 15
        _rectangle(q, 266, yy - 3, 7, 6, c, term)
        label(q, 303, yy, term)
        for j, data in enumerate(by.values()):
            label(q, 362 + j * 53, yy, f"{data[at][1][k]:.2f}", size=7.4)
    line(q, (260, 226), (495, 226), INK, 0.78, "Table bottom")
    return prs


def demo(folder):
    rows = list(synthetic())
    with (folder / "losses.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows(rows)
    losses(rows).save(folder / "losses.pptx")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("csv", type=Path)
    cli.add_argument("pptx", type=Path)
    cli.add_argument("--at", type=float, default=100)
    args = cli.parse_args()
    if args.pptx.exists():
        cli.error("choose an unused output name")
    try:
        losses(load_csv(args.csv), args.at).save(args.pptx)
    except (OSError, ValueError) as exc:
        cli.error(str(exc))
