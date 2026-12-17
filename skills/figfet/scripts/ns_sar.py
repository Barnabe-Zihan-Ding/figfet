"""Ideal five-bit SAR with first-order error feedback, in LSB units.

Trial thresholds are integer code boundaries, reconstruction levels are
mid-rise. Residue is input minus reconstruction. Feedback has unity gain.
The noise panels assume independent white quantization error, variance
Delta^2/12, and a brick-wall baseband. No circuit noise or overload.
"""

from math import sin, pi, log10, log2
from plot_grid import draw_grid, reserve
from symbols import (
    INK,
    BLUE,
    ORANGE,
    RED,
    GRID,
    WHITE,
    group,
    canvas,
    arrow,
    block,
    dot,
    line,
    label,
    route,
    circle,
    sub,
    comparator_symbol,
    shade,
    path,
    dashed,
)


def convert(x=21.10, previous=0.25):
    u = x + previous
    if not 0 <= u < 32:
        raise ValueError("quantizer overload")
    word = 0
    trials = []
    for j in range(4, -1, -1):
        candidate = word + 2**j
        keep = u >= candidate
        if keep:
            word = candidate
        trials.append((candidate, int(keep)))
    return trials, word, u - (word + 0.5)


def fraction(osr, shaped=True):
    """Integrated noise divided by the full-band white-error variance."""
    if osr < 1:
        raise ValueError("OSR must be at least one")
    w = pi / osr
    if not shaped:
        return 1 / osr
    if w < 0.001:
        return w**3 * (1 - w * w / 20 + w**4 / 840) / (3 * pi)
    return 2 * (w - sin(w)) / pi


def _loop(q):
    label(q, 139, 9, "(a)  First-order error-feedback SAR", size=8.5)
    label(q, 12, 33, "x[n]")
    arrow(q, (9, 45), (25, 45))
    circle(q, 9, 45)
    block(q, 25, 34, 32, 22, "T/H")
    arrow(q, (57, 45), (70, 45))
    circle(q, 79, 45, 9, WHITE, INK, "Sum")
    label(q, 79, 45, "Σ")
    label(q, 64, 36, "+")
    label(q, 87, 60, "+", BLUE)
    arrow(q, (88, 45), (150, 45))
    label(q, 116, 34, "u[n]")
    dot(q, 109, 45)
    comparator_symbol(q, 150, 54)
    arrow(q, (184, 54), (201, 54))
    block(q, 201, 37, 45, 34)
    label(q, 223.5, 48, "5-bit SAR")
    label(q, 223.5, 60, "logic")
    arrow(q, (246, 54), (286, 54))
    label(q, 268, 43, "D[4:0]")
    dot(q, 259, 54)
    route(q, [(259, 54), (259, 113)])
    arrow(q, (259, 113), (209, 113))
    block(q, 165, 101, 44, 24, "DAC")
    arrow(q, (165, 113), (118, 113))
    label(q, 146, 102, "y[n]")
    dot(q, 136, 113)
    line(q, (136, 113), (136, 63))
    arrow(q, (136, 63), (150, 63))
    arrow(q, (109, 45), (109, 104))
    circle(q, 109, 113, 9, WHITE, INK, "Difference")
    label(q, 109, 113, "Σ")
    label(q, 100, 96, "+")
    label(q, 125, 104, "−")
    arrow(q, (100, 113), (75, 113), BLUE, 1.23)
    label(q, 88, 104, "r[n]", BLUE)
    block(q, 30, 101, 45, 24, "z⁻¹", c=BLUE)
    route(q, [(30, 113), (13, 113), (13, 78), (79, 78)], BLUE, 1.2)
    arrow(q, (79, 78), (79, 54), BLUE, 1.2)
    label(q, 47, 70, "r[n−1]", BLUE)
    label(q, 80, 146, "r[n] = u[n] − y[n]", BLUE)
    label(q, 212, 146, "NTF(z) = 1 − z⁻¹", BLUE)
    label(q, 233, 104, "Code", size=7.2)


def _trials(q):
    trials, word, r = convert()
    label(q, 394, 9, "(b)  One conversion in LSB", size=8.5)
    label(q, 396, 25, "x = 21.10       r[n−1] = +0.25")

    def y(v):
        return 112 - 7.7 * (v - 16)

    lo = 328
    for i in range(6):
        xx = lo + 27 * i
        if i == 5:
            shade(q, xx, 41, 27, 77, True, True)
        label(
            q,
            xx + 13.5,
            36,
            sub("b", str(4 - i)) if i < 5 else "DAC",
            BLUE if i == 5 else INK,
        )
    for v in [16, 18, 20, 22, 24]:
        label(q, 317, y(v), str(v), size=7.1)
        line(q, (lo, y(v)), (490, y(v)), GRID, 0.45)
    for i in range(7):
        x = lo + 27 * i
        dashed(q, (x, 42), (x, 119), GRID, 0.45)
    line(q, (lo, 120), (490, 120))
    line(q, (lo, 42), (lo, 120))
    dashed(q, (lo, y(21.35)), (490, y(21.35)), ORANGE, 0.95)
    reserve(q, 412, 54, 39)
    label(q, 412, 54, "u = 21.35", ORANGE)
    pts = []
    for i, (v, d) in enumerate(trials + [(word + 0.5, None)]):
        x = lo + i * 27
        pts.extend([(x, y(v)), (x + 27, y(v))])
        label(
            q,
            x + 13.5,
            130,
            str(d) if d is not None else "21.5",
            BLUE if d is None or d else INK,
        )
        circle(q, x + 13.5, y(v), 1.52, WHITE, BLUE, "Trial")
    path(q, pts, BLUE, 1.2, "DAC thresholds")
    label(q, 312, 130, "Bit")
    label(q, 398, 146, f"D = {word:05b}       r[n] = {r:+.2f}".replace("-", "−"), BLUE)


def _axes(q, x0, x1, axis, yticks, xticks, bottom, log_x):
    draw_grid(
        q,
        (x0, axis(yticks[-1]), x1, bottom),
        [x for x, _ in xticks],
        [axis(t) for t in yticks],
        log_x=log_x,
    )
    for val in yticks:
        y = axis(val)
        label(q, x0 - 12, y, str(val).replace("-", "−"), size=7.1)
    for x, word in xticks:
        label(q, x, bottom + 9, word, size=7.1)
    a, b = map(axis, (yticks[0], yticks[-1]))
    path(q, [(x0, a), (x0, b), (x1, b), (x1, a), (x0, a)], INK, 0.96, "Frame")


def _shape(q):
    def x(f):
        return 38 + 211 * log10(1000 * f) / log10(500)

    def y(p):
        return 192 + (10 - p) * 1.84

    label(q, 133, 171, "(c)  Noise transfer", size=8.5)
    label(q, 12, 246, "Magnitude (dB)").rotation = 270
    label(q, 144, 324, sub("Normalized frequency,  f / f", "S"))
    shade(q, 38, y(10), x(1 / 32) - 38, y(-50) - y(10), True, True)
    _axes(
        q,
        38,
        249,
        y,
        range(-50, 11, 10),
        [(x(f), str(f)) for f in [0.001, 0.003, 0.01, 0.1, 0.5]],
        y(-50),
        (-3, log10(0.5)),
    )
    for xx, yy, span in [(76, y(5), 43), (92, 227, 39), (203, 256, 42), (111, 286, 49)]:
        reserve(q, xx, yy, span)
    line(q, (38, y(0)), (249, y(0)), RED, 1.24)
    label(q, 76, y(5), "Unshaped", RED)
    pts = []
    for i in range(201):
        f = 0.001 * 500 ** (i / 200)
        # Samples are equidistant on the log axis. Avoid a platform-dependent
        # pow/log round trip at integer PowerPoint drawing-unit boundaries.
        pts.append((38 + 211 * i / 200, round(y(20 * log10(2 * sin(pi * f))), 8)))
    path(q, pts, BLUE, 1.32, "Noise transfer magnitude")
    dashed(q, (x(1 / 32), y(10)), (x(1 / 32), y(-50)), INK, 0.6)
    label(q, 92, 227, "OSR = 16", BLUE)
    label(q, 203, 256, "20 dB/dec", BLUE)
    arrow(q, (193, 249), (174, 227), BLUE, 0.62, 3.4)
    label(q, 111, 286, "Signal band", BLUE)
    arrow(q, (46, 296), (x(1 / 32) - 6, 296), BLUE, 0.64, 3.3, True)


def _integral(q):
    label(q, 382, 171, "(d)  Integrated in-band noise", size=8.5)

    def x(m):
        return 295 + 195 * (log2(m) - 1) / 5

    def y(p):
        return 192 - p * 1.84

    label(q, 267, 247, "Relative power (dB)").rotation = 270
    label(q, 392, 324, "Oversampling ratio")
    osrs = [2**k for k in range(1, 7)]
    _axes(
        q,
        295,
        490,
        y,
        range(-60, 1, 10),
        [(x(m), str(m)) for m in osrs],
        y(-60),
        (log10(2), log10(64)),
    )
    a, b = [10 * log10(fraction(16, sh)) for sh in (False, True)]
    for xx, yy, span in [
        (438, 204, 43),
        (346, 268, 45),
        (x(16) + 29, y((a + b) / 2), 39),
        (348, 291, 60),
    ]:
        reserve(q, xx, yy, span)
    for sh, c in [(False, RED), (True, BLUE)]:
        pts = []
        for j in range(151):
            m = 2 ** (1 + j / 30)
            pts.append((295 + 195 * j / 150, round(y(10 * log10(fraction(m, sh))), 8)))
        path(q, pts, c, 1.28, "Shaped" if sh else "White")
        for m in osrs:
            u, v = x(m), y(10 * log10(fraction(m, sh)))
            if sh:
                circle(q, u, v, 1.98, WHITE, c, "Calculated noise")
            else:
                block(q, u - 1.85, v - 1.85, 3.7, 3.7, c=c)
    label(q, 438, 204, "Unshaped", RED)
    label(q, 346, 268, "First order", BLUE)
    arrow(q, (x(16), y(a) + 3), (x(16), y(b) - 3), INK, 0.66, 3.6, True)
    label(q, x(16) + 29, y((a + b) / 2), f"{a - b:.2f} dB")
    label(q, 348, 291, "0 dB = Δ² / 12")


def ns_sar():
    deck, root = canvas(335)
    for fun, name in [
        (_loop, "Residue loop"),
        (_trials, "Bit trials"),
        (_shape, "Noise transfer"),
        (_integral, "Integrated noise"),
    ]:
        fun(group(root, name))
    return deck
