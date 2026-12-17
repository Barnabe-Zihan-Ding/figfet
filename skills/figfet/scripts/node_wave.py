"""Small signal traces attached to circuit nodes, in print points.

Time can repeat at an ideal edge. Pass a shared span and vertical range for
traces whose timing or magnitudes must be compared. No synthetic smoothing.
"""

import math
from symbols import GRID, GREY, dashed, group, path


def project(points, x, y, w, h, *, window=None, limits=None):
    """Map (time, quantity) onto a top-left rectangle, retaining vertical steps."""
    samples = list(points)
    if len(samples) < 2 or min(w, h) <= 0 or not all(map(math.isfinite, (x, y, w, h))):
        raise ValueError("use a positive rectangle and at least two time points")
    if not all(math.isfinite(t) and math.isfinite(v) for t, v in samples):
        raise ValueError("use finite samples")
    if any(a[0] > b[0] for a, b in zip(samples, samples[1:])):
        raise ValueError("keep samples in time order")
    t0, t1 = window if window is not None else (samples[0][0], samples[-1][0])
    low, high = (
        limits if limits is not None else (min(v for _, v in samples), max(v for _, v in samples))
    )
    if not all(map(math.isfinite, (t0, t1, low, high))) or t1 <= t0 or low >= high:
        raise ValueError("use nonempty spans, supply limits for a flat trace")

    def xy(t, v):
        if not (t0 <= t <= t1 and low <= v <= high):
            raise ValueError("sample, event or level outside the requested range")
        return x + w * (t - t0) / (t1 - t0), y + h * (high - v) / (high - low)

    return [xy(t, v) for t, v in samples], xy


def pulse(
    g, x, y, w, h, points, color, name, *, guides=(), baseline=None, window=None, limits=None
):
    """Draw one editable polyline, plus optional time and baseline guides.

    Coordinates and guides use original units. The caller places the label
    and the electrical wire separately. This graphic is never part of a net.
    """
    points = list(points)
    pts, xy = project(points, x, y, w, h, window=window, limits=limits)
    times = [xy(t, points[0][1])[0] for t in guides]
    level = None if baseline is None else xy(points[0][0], baseline)[1]
    layer = group(g, "Node response / " + name)
    for u in times:
        dashed(layer, (u, y - 1.5), (u, y + h + 1.5), GRID, 0.49)
    if level is not None:
        dashed(layer, (x, level), (x + w, level), GREY, 0.48)
    path(layer, pts, color, 1.03, "Trace / " + name)
    return layer
