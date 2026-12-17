"""Ideal differential chopper with constant input-referred offset."""

from colors import VECTOR
from plot_grid import draw_grid
from symbols import (
    INK,
    BLUE,
    GRID,
    RED,
    WHITE,
    canvas,
    group,
    label,
    sub,
    block,
    circle,
    path,
    line,
    dashed,
    annotate,
    arrow,
)

GAIN = 20
VIN = 1.2
OFFSET = 0.4
GREEN = VECTOR["cancellation"]


def levels(duty):
    """Demodulated high and low phase outputs and their weighted mean, all mV."""
    if not 0 <= duty <= 1:
        raise ValueError("use a phase fraction between zero and one")
    high, low = GAIN * (VIN + OFFSET), GAIN * (VIN - OFFSET)
    return high, low, high * duty + low * (1 - duty)


def _commutator(g, x, y, sign, c):
    """Fixed terminal order. Crossing signal pairs have no junction."""
    block(g, x, y - 18, 45, 36, c=INK)
    for k in (-1, 1):
        a = (x, y + k * 10)
        b = (x + 45, y + k * 10 * sign)
        path(g, [a, (x + 8, a[1]), (x + 37, b[1]), b], c, 1.14, "Selected polarity")
    label(g, x + 22.5, y - 27, "Straight" if sign > 0 else "Crossed", c)


def _phase(g, y, positive):
    c = BLUE if positive else RED
    i = "1" if positive else "2"
    q = group(g, "Chop phase " + i)
    label(
        q, 141, y - 42, sub(("(a)" if positive else "(b)") + "  Signal routing in Φ", i), size=8.5
    )
    for x in (49, 187):
        _commutator(q, x, y, 1 if positive else -1, c)
    block(q, 116, y - 18, 49, 36)
    label(q, 140.5, y, "A")
    label(q, 140.5, y - 27, sub("V", "OS") + [(" = 0.4 mV", 0)])
    for k in (-1, 1):
        z = y + k * 10
        s = "+" if k == -1 else "−"
        for x in [122, 159]:
            label(q, x, z, s)
        label(q, 13, z, sub("V", "IN" + s))
        label(q, 269, z, sub("V", "O" + s))
        for a, b in [(27, 49), (94, 116), (165, 187), (232, 254)]:
            line(q, (a, z), (b, z), INK, 0.72)
        for x in [27, 254]:
            circle(q, x, z)
    high, low, _ = levels(0.5)
    op = "+" if positive else "−"
    value = high if positive else low
    label(
        q,
        141,
        y + 29,
        sub("V", "O")
        + sub(" = A(V", "IN")
        + sub(" " + op + " V", "OS")
        + [(f") = {value:g} mV", 0)],
        c,
    )


def chopper():
    prs, g = canvas(218)
    _phase(g, 52, True)
    _phase(g, 145, False)
    label(g, 140, 199, sub("A = 20,    V", "IN") + [(f" = {VIN:g} mV", 0)])
    q = group(g, "Demodulated differential voltage")
    label(q, 393, 10, "(c)  Equal phase durations", size=8.4)
    high, low, avg = levels(0.5)
    label(q, 315, 27, sub("V", "O") + [(" (mV)", 0)])
    for j in range(4):
        a = 324 + j * 42
        color = RED if j % 2 else BLUE
        if j:
            dashed(q, (a, 35), (a, 83), GRID)
        label(q, a + 21, 27, sub("Φ", str(1 + j % 2)), color)
        yy = 77 if j % 2 else 41
        line(q, (a, yy), (a + 42, yy), color, 1.32, "Demodulated level")
        if j:
            line(q, (a, 41), (a, 77), INK, 0.8, "Phase transition")
    for v, yy in [(high, 41), (avg, 59), (low, 77)]:
        label(q, 311, yy, f"{v:g}", size=7.1)
    dashed(q, (324, 59), (492, 59), GREEN, 0.96)
    line(q, (324, 34), (324, 85), INK, 0.72)
    arrow(q, (324, 85), (496, 85), INK, 0.65, 3.4)
    label(q, 409, 95, "Time")
    q = group(g, "Offset sensitivity to clock duty")
    label(q, 393, 112, "(d)  Residual offset after averaging", size=8.4)
    label(q, 406, 126, sub("V", "OS,out") + sub(" = (2D − 1) A V", "OS"))
    draw_grid(q, (324,137,492,189),[324+42*j for j in range(5)], [189-13*j for j in range(5)])
    from plot_grid import reserve
    reserve(q,360,149,54)
    for j in range(5):
        d = 0.4 + 0.05 * j
        x = 324 + 42 * j
        y = 189 - 13 * j
        label(q, x, 197, f"{100 * d:.0f}", size=7.1)
        label(q, 312, y, f"{round(levels(d)[2] - avg, 2):g}".replace("-", "−"), size=7.1)
    path(q, [(324, 137), (492, 137), (492, 189), (324, 189), (324, 137)], INK, 0.96, "Axes")
    label(q, 294, 163, "Offset (mV)").rotation = 270
    path(q, [(324, 189), (492, 137)], BLUE, 1.12, "Duty sensitivity")
    circle(q, 408, 163, 1.85, WHITE, GREEN, "Zero offset")
    label(q, 360, 149, "0 mV at 50%", GREEN)
    annotate(q, (389, 151), (405, 161), "leader", GREEN)
    label(q, 408, 209, sub("Duty of Φ", "1") + [(", D (%)", 0)])
    return prs
