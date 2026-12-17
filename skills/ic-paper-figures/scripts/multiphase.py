"""Ideal two-stage hybrid converter with a common regulated output.

A 2:1 series/parallel divider feeds two identical uncoupled buck phases.
Continuous conduction, stiff intermediate bus, ideal nonoverlap, zero
dead time and equal current sharing. Linear triangular ripple follows
inductor volt-seconds at the stated dc operating point. The control
blocks indicate signal polarity, not a simulated loop response.
"""

from symbols import (
    INK,
    BLUE,
    RED,
    ORANGE,
    GRID,
    canvas,
    group,
    cap,
    coil,
    switch,
    amp,
    ground,
    arrow,
    line,
    label,
    path,
    route,
    circle,
    dot,
    sub,
    dashed,
    block,
    resistor,
    shade,
)
from colors import VECTOR

VIN = 8.0
VX = VIN / 2
VO = 1.5
DUTY = VO / VX
L = 1e-6
FS = 2e6
LOAD = 2
GREEN = VECTOR["cancellation"]


def ripple(t, phase=0):
    """Inductor current in A at normalized time t, measured in cycles."""
    if phase not in (0, 1):
        raise ValueError("select phase 0 or 1")
    u = (t - phase / 2) % 1
    pp = (VX - VO) * DUTY / (FS * L)
    rise = u / DUTY if u < DUTY else (1 - u) / (1 - DUTY)
    return LOAD / 2 + pp * (rise - 0.5)


def extrema():
    corners = (0, DUTY, 0.5, 0.5 + DUTY)
    rows = [[ripple(u, p) for u in corners] for p in (0, 1)]
    rows.append([sum(a) for a in zip(*rows)])
    return [(min(a), max(a)) for a in rows]


def _power(q):
    label(q, 165, 10, "(a)  2:1 switched-capacitor stage and interleaved buck", size=8.5)
    line(q, (49, 35), (65, 35), INK, 1.45, "Supply rail")
    label(q, 57, 24, sub("V", "IN") + [(" = 8 V", 0)])
    last = 35
    for j, y in enumerate((51, 83, 123, 155)):
        line(q, (57, last), (57, y - 8))
        switch(q, 57, y, False, True)
        label(q, 72, y, sub("Φ", str(1 + j % 2)), ORANGE)
        last = y + 8
    line(q, (57, 163), (57, 177))
    ground(q, 57, 177)
    for y in [67, 139]:
        dot(q, 57, y)
        line(q, (26, y), (57, y))
    line(q, (26, 67), (26, 100.4))
    line(q, (26, 105.6), (26, 139))
    cap(q, 26, 103)
    label(q, 13, 103, sub("C", "F"))
    label(q, 33, 58, "A")
    label(q, 33, 148, "B")
    dot(q, 57, 103)
    route(q, [(57, 103), (118, 103), (118, 35), (308, 35)])
    dot(q, 96, 103)
    line(q, (96, 103), (96, 136.4))
    cap(q, 96, 139)
    line(q, (96, 141.6), (96, 177))
    ground(q, 96, 177)
    label(q, 108, 139, sub("C", "X"))
    label(q, 94, 94, sub("V", "X"))
    label(q, 219, 24, sub("V", "X") + [(" = 4 V", 0)])
    for k, x, sign, c in [(1, 149, 1, RED), (2, 308, -1, BLUE)]:
        if k == 1:
            dot(q, x, 35)
        line(q, (x, 35), (x, 61))
        line(q, (x, 77), (x, 129))
        line(q, (x, 145), (x, 177))
        ground(q, x, 177)
        for w, y in [("H", 69), ("L", 137)]:
            switch(q, x, y, False, True)
            label(q, x - 15 * sign, y, sub("G", w + str(k)), c)
        dot(q, x, 103)
        xx = x + 38 * sign
        line(q, (x, 103), (x + 22 * sign, 103))
        coil(q, xx, 103, c)
        label(q, xx, 118, sub("L", str(k)))
        arrow(q, (x + 15 * sign, 86), (x + 53 * sign, 86), c, 1.38, 4.8)
        label(q, xx, 77, sub("i", "L" + str(k)), c)
        label(q, x + 12 * sign, 114, sub("V", "SW" + str(k)), c)
    line(q, (203, 103), (254, 103))
    for x, delta in [(214, 2.6), (243, 13)]:
        dot(q, x, 103)
        line(q, (x, 103), (x, 141 - delta))
        line(q, (x, 141 + delta), (x, 177))
        ground(q, x, 177)
    resistor(q, 243, 141)
    cap(q, 214, 141)
    label(q, 201, 141, sub("C", "O"))
    label(q, 260, 141, sub("R", "L"))
    line(q, (228.5, 103), (228.5, 72))
    dot(q, 228.5, 103)
    circle(q, 228.5, 72)
    label(q, 228.5, 61, sub("V", "O") + [(" = 1.5 V", 0)])
    label(q, 74, 196, sub("V", "A") + sub(" − V", "B") + sub(" = V", "IN") + [(" / 2", 0)])
    label(
        q,
        229,
        196,
        sub("L", "1") + sub(" = L", "2") + sub(" = 1 µH      I", "O") + [(" = 2 A", 0)],
    )


def _loop(q):
    label(q, 418, 10, "(b)  Voltage control", size=8.5)
    label(q, 374, 27, sub("V", "REF"))
    label(q, 374, 70, sub("V", "O"))
    for y in [39, 57]:
        line(q, (374, y), (401, y))
        circle(q, 374, y)
    amp(q, 401, 48, 1, True, "EA")
    route(q, [(435, 48), (456, 48), (456, 104), (380, 104)])

    label(q, 456, 38, sub("V", "C"))
    for x, angle, k, c in [(380, "0°", "1", RED), (456, "180°", "2", BLUE)]:
        arrow(q, (x, 104), (x, 116))
        block(q, x - 29, 116, 58, 34, c=c)
        label(q, x, 127, "PWM " + angle, c)
        label(q, x, 139, "Gate driver", c)
        for sign, name in [(-1, "H"), (1, "L")]:
            xx = x + 15 * sign
            arrow(q, (xx, 150), (xx, 167), c)
            label(q, xx, 176, sub("G", name + k), c)
    dot(q, 456, 104)
    label(q, 419, 196, sub("D = V", "O") + sub(" / V", "X") + [(" = 3/8", 0)])


def _pulse(g, left, right, yy, d, shift, c):
    times = sorted(
        set(
            [0, 2] + [k + shift + u for k in range(-1, 3) for u in [0, d] if 0 < k + shift + u < 2]
        )
    )

    def xx(t):
        return left + (right - left) * t / 2

    pts = []
    for a, b in zip(times, times[1:]):
        y = yy - 11 if ((a + b) / 2 - shift) % 1 < d else yy
        pts.extend([(xx(a), y), (xx(b), y)])
    path(g, pts, c, 1.03, "Gate interval")


def _grid(q, left, r):
    for j in range(4):
        x = left + (r - left) * j / 4
        end = x + (r - left) * DUTY / 2
        shade(q, x, 231, end - x, 97, j % 2 == 1, True)
        if j:
            dashed(q, (x, 231), (x, 328), GRID, 0.5)
        dashed(q, (end, 231), (end, 328), GRID, 0.5)
    for j in range(5):
        x = left + (r - left) * j / 4
        line(q, (x, 328), (x, 331))
        label(q, x, 338, ["0", "0.5", "1", "1.5", "2"][j], size=7.1)
    line(q, (left, 328), (r, 328))
    label(q, (left + r) / 2, 351, sub("t / T", "S"))


def _gates(q):
    label(q, 125, 217, "(c)  Switching sequence at 2 MHz", size=8.5)
    _grid(q, 38, 240)
    for j, (key, k, c) in enumerate(
        [("Φ", "1", ORANGE), ("Φ", "2", ORANGE), ("G", "H1", RED), ("G", "H2", BLUE)]
    ):
        y = 247 + 23 * j
        _pulse(q, 38, 240, y, 0.5 if j < 2 else DUTY, 0.5 * (j % 2), c)
        label(q, 19, y - 5, sub(key, k), c)
    label(q, 206, 350, sub("G", "L") + sub(" = 1 − G", "H"), size=7.1)


def _waves(q):
    label(q, 377, 217, "(d)  Current sharing and ripple cancellation", size=8.5)
    _grid(q, 310, 486)
    for y, v in [(253, 1), (302, 2)]:
        dashed(q, (310, y), (486, y), INK, 0.45)
        label(q, 298, y, str(v), size=7.1)
    label(q, 266, 254, sub("i", "L1"), RED)
    label(q, 278, 254, sub("i", "L2"), BLUE)
    label(q, 272, 302, sub("i", "Σ"), GREEN)
    label(q, 272, 274, "(A)")
    times = sorted([k / 2 + t for k in range(4) for t in [0, DUTY]] + [2.0])
    for j, (low, high) in enumerate(extrema()):
        c = [RED, BLUE, GREEN][j]

        def at(t):
            return ripple(t, j) if j != 2 else ripple(t, 0) + ripple(t, 1)

        origin = 253 if j < 2 else 302
        pts = [(310 + 88 * t, origin - 76 * (at(t) - (1 if j < 2 else 2))) for t in times]
        path(q, pts, c, 1.15, "Inductor ripple" if j < 2 else "Sum ripple")
        if j == 1:
            continue
        delta = high - low
        x = 491
        arrow(q, (x, origin - 38 * delta), (x, origin + 38 * delta), INK, 0.6, 3.1, True)
        label(
            q,
            397,
            279 if j == 0 else 320,
            f"{delta * 1e3:.2f} mA p-p",
            BLUE if j == 0 else GREEN,
            size=7.1,
        )


def multiphase():
    deck, root = canvas(361)
    for fn, n in [
        (_power, "Hybrid power stage"),
        (_loop, "Matched PWM paths"),
        (_gates, "Divider and PWM timing"),
        (_waves, "Current ripple"),
    ]:
        fn(group(root, n))
    return deck
