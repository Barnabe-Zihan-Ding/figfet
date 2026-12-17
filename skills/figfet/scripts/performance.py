"""Synthetic 10-bit ADC with one transfer curve for both static and spectral tests.

Use integer input bins. Each point is a single 2048-sample coherent record.
The sinusoid is -1 dBFS, where 0 dBFS is the full-scale peak input. The power
spectrum is single-sided in dBc and includes the Nyquist bin at its true weight.
"""

from bisect import bisect_right
import cmath
import math
import random

from plot_grid import draw_grid, reserve
from symbols import (
    BLUE,
    INK,
    RED,
    WHITE,
    arrow,
    canvas,
    circle,
    dashed,
    group,
    label,
    path,
    sub,
)

CODES = 1024
N = 2048
FS_MHZ = 32
TONE = 181
SWEEP = (11, 73, TONE, 247, 307, 381, 443, 509, 593, 641, 733, 799, 869, 953, 1009)


def transitions():
    """Reference the code edges to the two full-scale endpoints, in LSB."""
    rng = random.Random(8274)
    levels = [0.0]
    for k in range(1, CODES):
        v = 2 * k / CODES - 1
        bow = 1.40 * (v - v**3)
        mismatch = 0.12 * math.sin(math.tau * k / 128) + rng.uniform(-0.11, 0.11)
        carry = 0.18 if k % 64 == 0 else 0
        levels.append(k + bow + mismatch + carry)
    return levels + [float(CODES)]


def _fft(x):
    """Unscaled radix-2 FFT for the fixed power-of-two record."""
    if len(x) == 1:
        return x
    even = _fft(x[::2])
    odd = _fft(x[1::2])
    term = [v * cmath.exp(-1j * math.tau * k / len(x)) for k, v in enumerate(odd)]
    return [a + b for a, b in zip(even, term)] + [a - b for a, b in zip(even, term)]


def spectrum(tone=TONE):
    """Return bin levels, SNDR, SFDR and strongest spur index for a synthetic test."""
    if not 0 < tone < N // 2 or math.gcd(tone, N) != 1:
        raise ValueError("select an odd carrier bin strictly below Nyquist")
    rng = random.Random(287 + tone)
    thresholds = transitions()[1:-1]
    x = [10 ** (-1 / 20) * math.sin(math.tau * tone * k / N) for k in range(N)]
    codes = []
    for k, u in enumerate(x):
        # A cubic function of the sample step models nonlinear acquisition error.
        v = u - 0.00145 * (u - x[k - 1]) ** 3
        codes.append(bisect_right(thresholds, (v + 1) * CODES / 2 + rng.gauss(0, 0.18)))
    fft = _fft(codes)
    power = [2 * abs(y) ** 2 for y in fft[: N // 2 + 1]]
    power[-1] /= 2
    carrier = power[tone]
    others = [k for k in range(1, len(power)) if k != tone]
    spur = max(others, key=power.__getitem__)
    sndr = 10 * math.log10(carrier / sum(power[k] for k in others))
    sfdr = 10 * math.log10(carrier / power[spur])
    return (
        [10 * math.log10(max(p / carrier, 1e-30)) for p in power[1:]],
        sndr,
        sfdr,
        spur,
    )


def _axes(g, x, y, title, xlabel, xticks, yticks):
    """Use physical label baselines and a constant frame across all four panels."""
    w, h = 212, 88
    label(g, x + w / 2, y - 12, title, size=8.35)
    draw_grid(
        g,
        (x, y, x + w, y + h),
        [x + w * (t - xticks[0]) / (xticks[-1] - xticks[0]) for t in xticks],
        [y + h * j / (len(yticks) - 1) for j in range(len(yticks))],
    )
    for j, val in enumerate(xticks):
        u = x + w * (val - xticks[0]) / (xticks[-1] - xticks[0])
        label(g, u, y + h + 9, str(val), size=7.1)
    for j, val in enumerate(yticks):
        v = y + h * j / (len(yticks) - 1)
        label(g, x - 13, v, f"{val:g}".replace("-", "−"), size=7.1)
    path(
        g,
        [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)],
        INK,
        0.96,
        "Plot frame",
    )
    label(g, x + w / 2, y + h + 22, xlabel)
    return lambda u, v: (x + w * u, y + h * (1 - v))


def _linearity(g):
    levels = transitions()
    dnl = [b - a - 1 for a, b in zip(levels, levels[1:])]
    inl = [a - i for i, a in enumerate(levels)]
    for title, yticks, series, y, xlabel in [
        (
            "(a)  Differential nonlinearity (LSB)",
            [0.5, 0.25, 0, -0.25, -0.5],
            dnl,
            21,
            "Output code",
        ),
        (
            "(b)  Endpoint integral nonlinearity (LSB)",
            [1, 0.5, 0, -0.5, -1],
            inl,
            159,
            "Code boundary",
        ),
    ]:
        panel = group(g, title)
        xticks = [0, 256, 512, 768, CODES - 1 if series is dnl else CODES]
        xy = _axes(panel, 29, y, title, xlabel, xticks, yticks)
        points = [
            xy(i / (len(series) - 1), 0.5 + v / (2 * yticks[0])) for i, v in enumerate(series)
        ]
        for v in (min(series), max(series)):
            reserve(
                panel,
                points[series.index(v)][0] + (-54 if v > 0 else 54),
                y + (8 if v > 0 else 80),
                23,
            )
        path(panel, points, BLUE, 0.39, "Static error")
        for value in (min(series), max(series)):
            x0, y0 = points[series.index(value)]
            dx = -54 if value > 0 else 54
            text_y = y + (8 if value > 0 else 80)
            circle(panel, x0, y0, 1.45, RED, RED, "Extremum")
            text = f"{value:+.2f}".replace("-", "−")
            label(panel, x0 + dx, text_y, text, RED)
            arrow(panel, (x0 + dx * 0.75, text_y), (x0 + dx * 0.06, y0), INK, 0.62, 3.4)


def _dynamic(g):
    q = group(g, "Output spectrum")
    xticks = [0, 4, 8, 12, 16]
    xy = _axes(
        q,
        279,
        21,
        "(c)  Output spectrum (dBc)",
        "Frequency (MHz)",
        xticks,
        [0, -35, -70, -105, -140],
    )
    db, sndr, sfdr, spur = spectrum()
    samples = [xy(2 * k / N, 1 + d / 140) for k, d in enumerate(db, 1)]
    x0, y0 = samples[TONE - 1]
    x1, y1 = samples[spur - 1]
    reserve(q, 298, 33.5, 34, 18)
    reserve(q, 365, 43, 38, 21)
    reserve(q, x1 + 17, y1 - 14, 14)
    reserve(q, 453, 33.5, 56, 18)
    reserve(q, 451, 55, 74)
    path(q, samples, BLUE, 0.39, "All non-DC bins")
    dashed(q, (x0, y0), (x0 + 26, y0), INK)
    dashed(q, (x0 + 26, y1), (x1 - 2, y1), INK)
    arrow(q, (x0 + 26, y0 + 1), (x0 + 26, y1 - 1), INK, 0.60, 3.6, True)
    label(q, 298, 29, sub("f", "IN"), BLUE)
    label(q, 298, 38, f"{TONE * FS_MHZ / N:.2f} MHz", BLUE, size=7.1, width=36)
    label(q, 365, 37, "SFDR")
    label(q, 365, 49, f"{sfdr:.2f} dB")
    circle(q, x1, y1, 1.6, WHITE, RED, "Strongest spur")
    arrow(q, (x1 + 10, y1 - 10), (x1 + 2.4, y1 - 1.7), RED, 0.64, 3)
    folded = (3 * TONE) % N
    harmonic = "H3" if spur == min(folded, N - folded) else "Spur"
    label(q, x1 + 17, y1 - 14, harmonic, RED)
    label(q, 453, 29, sub("f", "S") + [(f" = {FS_MHZ} MS/s", False)])
    label(q, 453, 38, f"N = {N}")
    label(q, 451, 55, f"SNDR = {sndr:.2f} dB")
    q = group(g, "SNDR and SFDR versus input frequency")
    xy = _axes(
        q,
        279,
        159,
        "(d)  Dynamic performance (dB)",
        "Input frequency (MHz)",
        xticks,
        [68, 64, 60, 56, 52],
    )
    reserve(q, 465, 171, 36)
    reserve(q, 411, 188, 25)
    reserve(q, 319, 232, 25)
    sweep = [(k, *spectrum(k)[1:3]) for k in SWEEP]
    for j, name, color in [(2, "SFDR", BLUE), (1, "SNDR", RED)]:
        tr = group(q, name)
        pts = [xy(2 * row[0] / N, (row[j] - 52) / 16) for row in sweep]
        path(tr, pts, color, 0.94, name)
        for u, v in pts:
            if j == 2:
                circle(tr, u, v, 1.5, WHITE, color, "SFDR sample")
            else:
                path(
                    tr,
                    [(u, v - 1.9), (u - 1.7, v + 1.55), (u + 1.7, v + 1.55)],
                    color,
                    0.28,
                    "SNDR sample",
                    True,
                )
    label(q, 465, 171, "−1 dBFS")
    label(q, 411, 188, "SFDR", BLUE)
    arrow(q, (396, 189), (373, 201), BLUE, 0.6, 3.3)
    label(q, 319, 232, "SNDR", RED)
    arrow(q, (320, 225), (317, 217), RED, 0.6, 3.3)


def performance():
    """Two matched columns of static and dynamic synthetic ADC tests."""
    prs, g = canvas(278)
    _linearity(g)
    _dynamic(g)
    return prs
