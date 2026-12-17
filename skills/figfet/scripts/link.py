"""Analytical eye and error probabilities for a synthetic 56 GBd PAM4 receiver.

Independent equiprobable symbols map to Gray words in amplitude order.
A raised cosine spans 0.44 UI around each nominal boundary. Sample time
error is Gaussian. Independent voltage noise has a 14 mV rms marginal.
Shifting all three slicer thresholds by the same amount preserves their
spacing. The receiver uses hard decisions without coding or equalization.

The visible eyes show 256 synthetic two-UI records. The histogram uses
a separate synthetic run at the same sample phase. Error rates are
integrated analytically over voltage and numerically over phase. Rare
errors are not inferred from the finite displayed record.
"""

from math import sqrt, erfc, cos, pi, exp, log10
from functools import lru_cache
from random import Random


from plot_grid import draw_grid, reserve
from symbols import (
    BLUE,
    ORANGE,
    RED,
    WHITE,
    INK,
    canvas,
    group,
    line,
    path,
    sub,
    arrow,
    label,
    dashed,
    circle,
    finish_deck,
)

LEVELS = (-300, -100, 100, 300)
GRAY = (0b00, 0b01, 0b11, 0b10)
REFS = (-200, 0, 200)
VNOISE = 14
JITTER = 0.024
EDGE = 0.44
UI = 1000 / 56


def shape(t):
    """Raised cosine edge, t measured in UI from its nominal crossing."""
    if t <= -EDGE / 2:
        return 0.0
    if t >= EDGE / 2:
        return 1.0
    return 0.5 - 0.5 * cos(pi * (0.5 + t / EDGE))


def _errors(i, v):
    k = sqrt(2) * VNOISE
    # Split by bit: sign vs center/outer magnitude under Gray labeling.
    sign = 0.5 * erfc((-v if i < 2 else v) / k)
    if i == 0:
        amp = 0.5 * (erfc((-200 - v) / k) - erfc((200 - v) / k))
    elif i == 3:
        amp = 0.5 * (erfc((v - 200) / k) - erfc((v + 200) / k))
    else:
        amp = 0.5 * (erfc((v + 200) / k) + erfc((200 - v) / k))
    return (sign + amp) / 2


@lru_cache(maxsize=None)
def _instant(s, offset):
    f = shape(abs(s) / 1000 - 0.5)
    if f == 0:
        return sum(_errors(i, v - offset) for i, v in enumerate(LEVELS)) / 4
    if f == 1:
        return 0.5
    return (
        sum(_errors(i, v + (u - v) * f - offset) for i, v in enumerate(LEVELS) for u in LEVELS)
        / 16
    )


def ber(t, offset=0, jitter=JITTER):
    """Integrate Gaussian phase jitter on a 1-mUI grid out to 10 sigma."""
    center = int(round(t * 1000))
    if not jitter:
        return _instant(center, offset)
    r = int(10000 * jitter)
    sigma = jitter * 1000
    return sum(
        _instant(center + j, offset) * exp(-0.5 * (j / sigma) ** 2) for j in range(-r, r + 1)
    ) / (sigma * sqrt(2 * pi))


def width(target, offset=0):
    left, right = 0, 500
    if ber(0, offset) >= target:
        return 0
    while right - left > 1:
        mid = (left + right) // 2
        if ber(mid / 1000, offset) < target:
            left = mid
        else:
            right = mid
    bl, br = ber(left / 1000, offset), ber(right / 1000, offset)
    return 0.002 * (left + (target - bl) / (br - bl))


def _frame(g, x0, x1, y0, y1, title, xaxes, yaxes, xtitle, ytitle):
    label(g, (x0 + x1) / 2, y0 - 12, title, size=8.3)
    label(g, (x0 + x1) / 2, y1 + 21, xtitle)
    label(g, x0 - 30, (y0 + y1) / 2, ytitle).rotation = 270
    draw_grid(g, (x0,y0,x1,y1), [a for a,_ in xaxes], [b for b,_ in yaxes], transient=True)
    for x, tick in xaxes:
        label(g, x, y1 + 8, tick, size=7.1)
    for y, tick in yaxes:
        label(g, x0 - 13, y, tick, size=7.1)
    path(g, [(x0, y0), (x0, y1), (x1, y1), (x1, y0), (x0, y0)], INK, 0.96, "Frame")


def _upper_axes(g, eye):
    def y(v):
        return 97 - 0.1925 * v

    yt = [(y(v), str(v).replace("-", "−")) for v in range(-400, 401, 100)]
    if eye:
        xt = [(176 + 136 * t, f"{t:g}".replace("-", "−")) for t in (-1, -0.5, 0, 0.5, 1)]
        _frame(
            g,
            40,
            312,
            20,
            174,
            "(a)  Synthetic 112 Gb/s PAM4 eye",
            xt,
            yt,
            "Time relative to sampling instant (UI)",
            "Voltage (mV)",
        )
    else:
        xt = [(356 + 17 * t, str(t)) for t in (0, 2, 4, 6, 8)]
        _frame(
            g,
            356,
            492,
            20,
            174,
            "(b)  Center samples",
            xt,
            yt,
            "Probability per 8 mV bin (%)",
            "Voltage (mV)",
        )
    return y


def _eye(g):
    y = _upper_axes(group(g, "Two UI axes"), True)

    def x(t):
        return 176 + 136 * t

    rng = Random(2756)
    records = []
    for a in LEVELS:
        for b in LEVELS:
            for c in LEVELS:
                for _ in range(4):
                    shift = rng.gauss(0, JITTER)
                    noise = [rng.gauss(0, VNOISE) for _ in range(42)]
                    pts = []
                    for j in range(161):
                        t = j / 80 - 1
                        # Smooth interpolation preserves the Gaussian marginal.
                        k = j // 4
                        u = pi * (j % 4) / 8
                        dv = noise[k] * cos(u) + noise[k + 1] * cos(pi / 2 - u)
                        v = a + (b - a) * shape(t + shift + 0.5) + (c - b) * shape(t + shift - 0.5)
                        pts.append((x(t), y(v + dv)))
                    records.append((abs(shift), b, pts))
    traces = group(g, "256 synthetic two-UI records")
    buckets = {v: group(traces, f"Center level {v} mV") for v in LEVELS}
    for j, (_, b, pts) in enumerate(sorted(records, reverse=True)):
        ink = ("ADCDFB", "82B6FD", "519BFF", "226EFC")[j // 64]
        path(buckets[b], pts, ink, 0.31, "PAM4 record")
    curves = group(g, "Nominal transition trajectories")
    for edge in (-0.5, 0.5):
        for a in LEVELS:
            for b in LEVELS:
                pts = []
                for j in range(61):
                    dt = j / 60 - 0.5
                    pts.append((x(edge + dt), y(a + (b - a) * shape(dt))))
                path(curves, pts, BLUE, 0.48, "Zero-noise trajectory")
    for ref in REFS:
        dashed(g, (x(-0.25), y(ref)), (x(0.25), y(ref)), INK, 0.64)
        circle(g, x(0), y(ref), 2.15, ORANGE, INK, "Slicer threshold")


def _histogram(g):
    y = _upper_axes(group(g, "Distribution axes"), False)
    for level in LEVELS:
        reserve(g, 479, y(level), 13)
    for level in (200, 0):
        reserve(g, 425, y(level), 44)
    reserve(g, 421, y(-200), 62, 12, legend=True)
    rng = Random(981)
    bins = [0] * 100
    count = 32768
    for _ in range(count):
        v = rng.choice(LEVELS) + rng.gauss(0, VNOISE)
        bins[int((400 + v) // 8)] += 1
    bars = group(g, "Mid-UI amplitude histogram")

    def x(p):
        return 356 + p * 1700

    for j, n in enumerate(bins):
        if n:
            lo = j * 8 - 400
            pts = [
                (x(0), y(lo)),
                (x(n / count), y(lo)),
                (x(n / count), y(lo + 8)),
                (x(0), y(lo + 8)),
            ]
            path(bars, pts, "75B6FF", 0.24, "8 mV bin", True)
            line(bars, (x(0), y(lo)), (x(n / count), y(lo)), BLUE, 0.4)
            line(bars, (x(n / count), y(lo)), (x(n / count), y(lo + 8)), BLUE, 0.5)
            line(bars, (x(0), y(lo + 8)), (x(n / count), y(lo + 8)), BLUE, 0.4)
    curve = group(g, "Analytical bin probabilities")
    s = VNOISE * sqrt(2)
    for v in LEVELS:
        pts = []
        for u in range(-64, 65):
            p = (erfc((u - 4) / s) - erfc((u + 4) / s)) / 8
            pts.append((x(p), y(v + u)))
        path(curve, pts, ORANGE, 1.04, "Gaussian bin probability")
    line(g, (356, 20), (356, 174), INK, 0.84)
    for i, word in enumerate(GRAY):
        label(g, 479, y(LEVELS[i]), f"{word:02b}", size=8.3)
    label(g, 425, y(200), "N = 32 768")
    label(g, 425, y(0), sub("σ", "V") + [(" = 14 mV", 0)])
    line(g, (394, y(-200)), (413, y(-200)), ORANGE, 1.2)
    label(g, 436, y(-200), "Model")


def _bathtub(g):
    def x(t):
        return 176 + 272 * t

    def y(p):
        return 224 - log10(p) * 7

    xt = [(x(t), f"{t:g}".replace("-", "−")) for t in (-0.5, -0.25, 0, 0.25, 0.5)]
    yt = [
        (y(10 ** (-i)), r)
        for i, r in [(0, "1"), (3, "10⁻³"), (6, "10⁻⁶"), (9, "10⁻⁹"), (12, "10⁻¹²")]
    ]
    _frame(
        g,
        40,
        312,
        224,
        315,
        "(c)  Modeled BER at nominal thresholds",
        xt,
        yt,
        "Sampling offset (UI)",
        "Bit error rate",
    )
    reserve(g, 172, 241, 79, 24, legend=True)
    reserve(g, 176, 277, 80)
    for jitter, ink in [(0, RED), (JITTER, BLUE)]:
        pts = [(x(j / 1000), y(ber(j / 1000, jitter=jitter))) for j in range(-500, 501, 2)]
        curve = path(g, pts, ink, 1.25, "Bathtub, jitter = %.3f UI" % jitter)
        if not jitter:
            from pptx.enum.dml import MSO_LINE_DASH_STYLE

            curve.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    for i, ink in enumerate([RED, BLUE]):
        v = 235 + 12 * i
        if i:
            line(g, (137, v), (153, v), ink, 1.2)
        else:
            for start in (137, 143, 149):
                line(g, (start, v), (start + 4, v), ink, 1.2)
        label(g, 185, v, sub("σ", "t") + [((" = 0" if not i else " = 24 mUI"), 0)])
    w = width(1e-6)
    arrow(g, (x(-w / 2), y(1e-6)), (x(w / 2), y(1e-6)), INK, 0.78, 4.1, True)
    for t in (-w / 2, w / 2):
        circle(g, x(t), y(1e-6), 1.62, WHITE, BLUE, "BER crossing")
    label(g, 176, 277, f"{w:.3f} UI  ({w * UI:.2f} ps)", BLUE, 8.3)


def _contour(target):
    """One quadrant. Resolve the nearly horizontal center of each contour."""
    lo, hi = 0, 100
    for _ in range(32):
        mid = (lo + hi) / 2
        if _instant(0, mid) < target:
            lo = mid
        else:
            hi = mid
    pts = []
    for j in range(33):
        v = lo * (1 - (1 - j / 33) ** 3)
        pts.append((width(target, v) / 2, v))
    pts.append((0, lo))
    return pts


def _mask(g):
    def x(t):
        return 424 + 136 * t

    def y(v):
        return 269.5 - 45.5 * v / 80

    xt = [(x(t), f"{t:g}".replace("-", "−")) for t in (-0.5, -0.25, 0, 0.25, 0.5)]
    yt = [(y(t), str(t).replace("-", "−")) for t in (-80, -40, 0, 40, 80)]
    _frame(
        g,
        356,
        492,
        224,
        315,
        "(d)  BER contours at 24 mUI rms",
        xt,
        yt,
        "Sampling offset (UI)",
        "Slicer offset (mV)",
    )
    for exponent, ink, fill, legend, yy in [
        (3, RED, "FEF2F2", "10⁻³", 52),
        (6, BLUE, "F3F3FF", "10⁻⁶", 26),
        (9, "563383", "ECE3F4", "10⁻⁹", 0),
    ]:
        q = _contour(10 ** (-exponent))
        pts = [
            (x(a * t), y(b * v))
            for a, b, values in [(1, 1, q), (-1, 1, q[::-1]), (-1, -1, q), (1, -1, q[::-1])]
            for t, v in values
        ]
        path(g, pts, fill, 0.12, "BER area", True)
        path(g, pts, ink, 1.1, "BER contour")
        label(g, 424, y(yy), legend, ink)


def link():
    prs, root = canvas(345)
    _eye(group(root, "Synthetic PAM4 eye"))
    _histogram(group(root, "Center samples and Gray labels"))
    _bathtub(group(root, "Jitter penalty"))
    _mask(group(root, "Joint timing and voltage offsets"))
    _instant.cache_clear()
    return prs


if __name__ == "__main__":
    finish_deck(link()).save("link.pptx")
