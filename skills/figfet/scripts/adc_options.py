"""Three native layouts for one set of static and dynamic ADC tests.

Use the same trace data in every layout. Remap the sample coordinates rather
than scaling PowerPoint groups so text, markers and strokes keep their sizes.
"""

import performance as adc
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


def _frame(g, rect, xticks, yticks, title, xlabel):
    x, y, w, h = rect
    if title:
        label(g, x + w / 2, y - 12, title, size=8.35)
    if xlabel:
        label(g, x + w / 2, y + h + 22, xlabel)

    def xy(a, b):
        return (
            x + w * a / xticks[-1],
            y + h * (yticks[0] - b) / (yticks[0] - yticks[-1]),
        )

    draw_grid(
        g,
        (x, y, x + w, y + h),
        [xy(a, 0)[0] for a in xticks],
        [xy(0, b)[1] for b in yticks],
    )
    for a in xticks:
        u, _ = xy(a, 0)
        label(g, u, y + h + 9, str(a), size=7.1)
    for b in yticks:
        _, v = xy(0, b)
        label(g, x - 13, v, f"{b:g}".replace("-", "−"), size=7.1)
    path(
        g,
        [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)],
        INK,
        0.96,
        "Plot frame",
    )
    return xy


def _static(parent, rect, letter, integral, strip=False):
    x, y, w, h = rect
    levels = adc.transitions()
    if integral:
        values = [v - i for i, v in enumerate(levels)]
        name = "Endpoint INL"
        xlabel = "Code boundary"
        ticks = (1, 0.5, 0, -0.5, -1)
    else:
        values = [b - a - 1 for a, b in zip(levels, levels[1:])]
        name = "DNL"
        xlabel = "Output code"
        ticks = (0.5, 0.25, 0, -0.25, -0.5)
    title = f"({letter})  {name} (LSB)"
    g = group(parent, title)
    if strip:
        label(g, 38, y + h / 2 - 14, f"({letter})  {name}", size=8.35)
        label(g, 38, y + h / 2 - 2, "(LSB)")
        label(g, 38, y + h / 2 + 14, xlabel, size=7.1)
    xy = _frame(
        g,
        rect,
        (0, 256, 512, 768, len(values) - 1),
        ticks,
        None if strip else title,
        None if strip else xlabel,
    )
    pts = [xy(i, v) for i, v in enumerate(values)]
    for v in (min(values), max(values)):
        reserve(
            g,
            pts[values.index(v)][0] + (1 if v < 0 else -1) * min(w * 0.31, 61),
            y + h - 6 if v < 0 else y + 6,
            23,
        )
    path(g, pts, BLUE, 0.39, "Static error")
    for v in (min(values), max(values)):
        u, t = pts[values.index(v)]
        sign = 1 if v < 0 else -1
        dx = sign * min(w * 0.31, 61)
        height = y + h - 6 if v < 0 else y + 6
        circle(g, u, t, 1.45, RED, RED, "Extremum")
        label(g, u + dx, height, f"{v:+.2f}".replace("-", "−"), RED)
        arrow(g, (u + dx - sign * 13, height), (u + sign * 3, t), INK, 0.62, 3.4)


def _spectrum(parent, rect, letter):
    x, y, w, h = rect
    g = group(parent, "Output spectrum")
    wide = w > 300
    ticks = range(0, 17, 2 if wide else 4)
    xy = _frame(
        g,
        rect,
        ticks,
        (0, -35, -70, -105, -140),
        f"({letter})  Output spectrum (dBc)",
        "Frequency (MHz)",
    )
    db, sndr, sfdr, spur = adc.spectrum()
    df = adc.FS_MHZ / adc.N
    samples = [xy(k * df, v) for k, v in enumerate(db, 1)]
    u, v = samples[adc.TONE - 1]
    a, b = samples[spur - 1]
    dim = u + w * 0.123
    reserve(g, (u + x) / 2, y + 12.5, 34, 18)
    reserve(g, (dim + a) / 2, (v + b) / 2, 37, 21)
    reserve(g, a + 17, b - 14, 14)
    if wide:
        reserve(g, x + w - 136, y + 17.5, 55, 23)
        reserve(g, x + w - 52, y + 17.5, 74, 23)
    else:
        reserve(g, x + w - 40, y + 18, 74, 30)
    path(g, samples, BLUE, 0.39, "All non-DC bins")
    dashed(g, (u, v), (dim, v), INK)
    dashed(g, (dim, b), (a - 2, b), INK)
    arrow(g, (dim, v + 1), (dim, b - 1), INK, 0.60, 3.6, True)
    label(g, (u + x) / 2, y + 8, sub("f", "IN"), BLUE)
    label(g, (u + x) / 2, y + 17, f"{adc.TONE * df:.2f} MHz", BLUE, size=7.1, width=36)
    label(g, (dim + a) / 2, (v + b) / 2 - 6, "SFDR")
    label(g, (dim + a) / 2, (v + b) / 2 + 6, f"{sfdr:.2f} dB")
    circle(g, a, b, 1.6, WHITE, RED, "Strongest spur")
    folded = (3 * adc.TONE) % adc.N
    harmonic = "H3" if spur == min(folded, adc.N - folded) else "Spur"
    arrow(g, (a + 10, b - 10), (a + 2.4, b - 1.7), RED, 0.64, 3)
    label(g, a + 17, b - 14, harmonic, RED)
    fs = sub("f", "S") + [(f" = {adc.FS_MHZ} MS/s", False)]
    if wide:
        label(g, x + w - 136, y + 11, fs)
        label(g, x + w - 136, y + 24, f"N = {adc.N}")
        label(g, x + w - 52, y + 11, "−1 dBFS")
        label(g, x + w - 52, y + 24, f"SNDR = {sndr:.2f} dB")
    else:
        label(g, x + w - 38, y + 8, fs)
        label(g, x + w - 38, y + 17, f"N = {adc.N}")
        label(g, x + w - 40, y + 28, f"SNDR = {sndr:.2f} dB")


def _sweep(parent, rect, letter):
    x, y, w, h = rect
    g = group(parent, "SNDR and SFDR versus input frequency")
    xy = _frame(
        g,
        rect,
        (0, 4, 8, 12, 16),
        (68, 64, 60, 56, 52),
        f"({letter})  Dynamic performance (dB)",
        "Input frequency (MHz)",
    )
    values = [(k * adc.FS_MHZ / adc.N, *adc.spectrum(k)[1:3]) for k in adc.SWEEP]
    reserve(g, x + w - 26, y + 12, 36)
    for index, j, dx, dy in ((6, 2, 35, -16), (3, 1, -6, 18)):
        u, v = xy(values[index][0], values[index][j])
        reserve(g, u + dx, v + dy, 25)
    for j, name, color in [(2, "SFDR", BLUE), (1, "SNDR", RED)]:
        q = group(g, name)
        pts = [xy(row[0], row[j]) for row in values]
        path(q, pts, color, 0.94, name)
        for u, v in pts:
            if j == 2:
                circle(q, u, v, 1.5, WHITE, color, "SFDR sample")
            else:
                path(
                    q,
                    [(u, v - 1.9), (u - 1.7, v + 1.55), (u + 1.7, v + 1.55)],
                    color,
                    0.28,
                    "SNDR sample",
                    True,
                )
        if j == 2:
            u, v = pts[6]
            label(q, u + 35, v - 16, name, color)
            arrow(q, (u + 20, v - 15), (u + 2, v - 3), color, 0.60, 3.3)
        else:
            u, v = pts[3]
            label(q, u - 6, v + 18, name, color)
            arrow(q, (u - 5, v + 12), (u - 1, v + 3), color, 0.60, 3.3)
    label(g, x + w - 26, y + 12, "−1 dBFS")


def _spectrum_first():
    prs, g = canvas(278)
    _spectrum(g, (29, 21, 462, 99), "a")
    _sweep(g, (29, 170, 132, 77), "b")
    _static(g, (194, 170, 132, 77), "c", False)
    _static(g, (359, 170, 132, 77), "d", True)
    return prs


def _linearity_first():
    prs, g = canvas(278)
    _static(g, (96, 9, 395, 55), "a", False, strip=True)
    _static(g, (96, 87, 395, 55), "b", True, strip=True)
    _spectrum(g, (29, 176, 212, 71), "c")
    _sweep(g, (279, 176, 212, 71), "d")
    return prs


def adc_options():
    """Return independent, equally sized decks. Titles belong to the selector."""
    return [
        ("Balanced panels", adc.performance()),
        ("Spectrum first", _spectrum_first()),
        ("Linearity first", _linearity_first()),
    ]
