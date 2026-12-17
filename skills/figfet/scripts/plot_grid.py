"""Draw reference-scale grid lines in placed points, behind the plotted data."""

import math
from colors import GREY, VECTOR
from symbols import line


def divisions(start, stop, ticks, *, decades=None, transient=False):
    """Return primary and secondary positions. Tick labels stay on the data scale."""
    if stop <= start:
        raise ValueError("grid needs a positive span")
    ticks = sorted(set(ticks))
    majors, minors = set(ticks), set()
    if decades is not None:
        lo, hi = decades
        if not hi > lo:
            raise ValueError("invalid logarithmic span")
        pitch = (stop - start) / (hi - lo)
        # Use true 2...9 logarithmic positions where they remain distinguishable.
        factors = (
            range(2, 10)
            if pitch >= 60
            else (2, 5)
            if pitch >= 24
            else (3,)
            if pitch >= 11
            else ()
        )
        for n in range(math.floor(lo), math.ceil(hi) + 1):
            x = start + (n - lo) * pitch
            majors.add(x)
            minors.update(x + math.log10(f) * pitch for f in factors)
    elif len(ticks) > 1:
        step = (ticks[-1] - ticks[0]) / (len(ticks) - 1)
        regular = all(abs(b - a - step) < 0.02 for a, b in zip(ticks, ticks[1:]))
        # Extend a regular grid to a partial interval without inventing labels.
        pairs = list(zip(ticks, ticks[1:]))
        if regular:
            pairs.extend([(ticks[0] - step, ticks[0]), (ticks[-1], ticks[-1] + step)])
        for a, b in pairs:
            width = b - a
            count = 5 if width >= 25 and not transient else 2 if width >= 10 else 1
            minors.update(a + width * i / count for i in range(1, count))
    main = []
    for t in sorted(majors):
        if start + 1 < t < stop - 1 and (not main or t - main[-1] > 1.0):
            main.append(t)
    sub = []
    for t in sorted(minors):
        if (
            start + 1 < t < stop - 1
            and min(abs(t - m) for m in [start, stop, *main]) >= 2.5
        ):
            if not sub or t - sub[-1] >= 2.5:
                sub.append(t)
    return main, sub


def draw_grid(g, box, xticks, yticks, *, log_x=None, transient=False):
    """Place the two line families. The caller owns the data, border and labels."""
    left, top, right, bottom = box
    for vertical, limits, ticks, log in [
        (True, (left, right), xticks, log_x),
        (False, (top, bottom), yticks, None),
    ]:
        major, minor = divisions(*limits, ticks, decades=log, transient=transient)
        for seq, ink, weight, role in [
            (minor, VECTOR["inactive"], 0.33, "Minor grid"),
            (major, GREY, 0.48, "Grid"),
        ]:
            for p in seq:
                a, b = ((p, top), (p, bottom)) if vertical else ((left, p), (right, p))
                line(g, a, b, ink, weight, role)


def reserve(g, x, y, w, h=9, *, legend=False):
    """Clear a centered label or legend area. Call after the grid, before the data."""
    from pptx.enum.shapes import MSO_SHAPE
    from symbols import WHITE, INK, rgb, stroke, unit

    area = g.add_shape(MSO_SHAPE.RECTANGLE, *map(unit, (x - w / 2, y - h / 2, w, h)))
    area.fill.solid()
    area.fill.fore_color.rgb = rgb(WHITE)
    stroke(area, "Legend area" if legend else "Reading area", INK, 0.58)
    if not legend:
        area.line.fill.background()
