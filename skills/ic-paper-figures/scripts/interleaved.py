"""Ideal two-phase synchronous buck with exact ripple cancellation.

Each switch closes for one half-period, without dead time. The legs share
an ideal supply and a parallel C_O / R_L load. Both inductor currents are
defined toward the output. In A, H1 and L2 conduct; B swaps the roles.
At V_O = V_IN / 2 the two slopes are opposite for equal, uncoupled L.
Choose the balanced CCM solution. Each branch has mean I_O / 2 and
peak-to-peak ripple V_IN T_S / (4 L). The sum is constant, so C_O carries
no ripple current. These are analytical waveforms, not measured data.
"""

from colors import VECTOR
from symbols import (
    BLUE,
    GREY,
    INK,
    ORANGE,
    annotate,
    arrow,
    canvas,
    cap,
    circle,
    coil,
    dashed,
    dot,
    finish_deck,
    ground,
    group,
    label,
    line,
    path,
    resistor,
    signal_path,
    sub,
    switch,
)

GREEN = VECTOR["cancellation"]
OFF = VECTOR["inactive"]
COLORS = (ORANGE, BLUE)
STATES = ("A", "B")


def _leg(g, center, branch, high):
    """Draw one inward-facing phase. The x reflection never flips text."""
    d = 1 if branch == 0 else -1
    k = str(branch + 1)
    x, xc = center - d * 92, center - d * 47
    color = COLORS[branch]
    rail, sw, gnd = 17, 65, 113
    g = group(g, "Power leg " + k)
    for lo, hi, name, on in [(rail, sw, "H", high), (sw, gnd, "L", not high)]:
        device = group(g, "S" + name + k + (" conducting" if on else " open"))
        y = (lo + hi) / 2
        c = color if on else OFF
        line(device, (x, lo), (x, y - 8), c, 0.96 if on else 0.75)
        line(device, (x, y + 8), (x, hi), c, 0.96 if on else 0.75)
        switch(device, x, y, closed=on, vertical=True, c=c)
        label(device, x - d * 18, y, sub("S", name + k), color if on else GREY)
    ground(g, x, gnd)
    dot(g, x, rail)
    line(g, (x, sw), (xc - 16 * d, sw), color, 0.94)
    dot(g, x, sw, color)
    label(g, x - d * 18, sw, sub("v", "SW" + k))
    coil(g, xc, sw, color)
    line(g, (xc + 16 * d, sw), (center - 17 * d, sw), color, 0.94)
    # Place the overlay on the side from which current arrives.
    sign = -1 if high else 1
    ax = x + d * 10
    ay = sw + sign * 11
    signal_path(g, [(ax, sw + sign * 41), (ax, ay), (center - d * 22, ay)], color)
    label(g, xc, sw - sign * 13, sub("L", k))
    # A small diagonal arrow reports the sign of di/dt, not current direction.
    trend = group(g, "Rising current" if high else "Falling current")
    yt = sw + sign * 22
    label(trend, xc - 6, yt, sub("i", "L" + k), color, 8.3)
    arrow(trend, (xc + 2, yt - 2.65 * sign), (xc + 11, yt + 2.65 * sign), color, 0.95, 3.8)


def _state(g, center, state):
    g = group(g, "Interval " + STATES[state])
    q = group(g, "Common input supply")
    line(q, (center - 97, 17), (center + 97, 17), INK, 1.45, "Supply rail")
    label(q, center, 8, sub("V", "IN"))
    for b in (0, 1):
        _leg(g, center, b, b == state)

    q = group(g, "Summing node and output load")
    line(q, (center - 17, 65), (center + 17, 65))
    line(q, (center, 42), (center, 65))
    dot(q, center, 65)
    circle(q, center, 42)
    label(q, center, 33, sub("V", "O") + sub(" = V", "IN") + [(" / 2", 0)])
    for d, half, sym, txt in [(-1, 2.6, cap, sub("C", "O")), (1, 13, resistor, sub("R", "L"))]:
        x = center + d * 17
        dot(q, x, 65)
        line(q, (x, 65), (x, 91 - half))
        sym(q, x, 91)
        line(q, (x, 91 + half), (x, 113))
        ground(q, x, 113)
        label(q, x + 13 * d, 95, txt)
    annotate(q, (center + 5, 77), (center + 5, 103), "current")
    label(q, center - 5, 90, sub("I", "O"))
    key = STATES[state]
    msg = sub("Φ", key) + sub("     S", "H" + str(1 + state)) + sub(" and S", "L" + str(2 - state))
    label(g, center, 131, msg + [(" conduct", 0)], COLORS[state], 8.4)


def _timing(g):
    x0, step, count = 44, 70, 6
    xs = [x0 + i * step for i in range(count + 1)]
    a, b = xs[0], xs[-1]
    q = group(g, "Half-periods")
    for i, x in enumerate(xs[:-1]):
        phase = i % 2
        band = "FFF6ED" if not phase else "F3F3FF"
        pts = [(x, 146), (x + step, 146), (x + step, 290), (x, 290)]
        path(q, pts, band, 0.01, "Interval " + STATES[phase], True)
        label(q, x + step / 2, 154, sub("Φ", STATES[phase]), COLORS[phase], 8.4)
    for x in xs:
        dashed(q, (x, 146), (x, 296), "ABABAB", 0.47)
    q = group(g, "Switch-node voltages")
    for branch, top in enumerate((166, 194)):
        color, k = COLORS[branch], str(branch + 1)
        pts = []
        for i, (x, end) in enumerate(zip(xs, xs[1:])):
            y = top + (0 if i % 2 == branch else 16)
            pts.extend([(x, y), (end, y)])
        path(q, pts, color, 1.13, "Switch voltage " + k)
        label(q, 21, top + 8, sub("v", "SW" + k), color, 8.4)
        label(q, 478, top, sub("V", "IN"))
        label(q, 478, top + 16, "0", size=7.1)

    q = group(g, "Balanced continuous inductor currents")
    dashed(q, (a, 243), (b, 243), GREY, 0.52)
    # Symmetric positive triangles. Their ordinate is referenced to I_O / 2.
    for branch, color in enumerate(COLORS):
        pts = [(x, 260 if i % 2 == branch else 226) for i, x in enumerate(xs)]
        path(q, pts, color, 1.35, "Inductor current " + str(branch + 1))
        label(q, 21, pts[0][1], sub("i", "L" + str(branch + 1)), color, 8.4)
    label(q, 21, 243, sub("I", "O") + [(" / 2", 0)])
    for y in [226, 260]:
        line(q, (b + 2, y), (b + 13, y), GREY, 0.5, "Ripple limit")
    annotate(q, (b + 9, 226), (b + 9, 260), "dimension")
    label(q, 488, 243, sub("Δi", "L"))
    q = group(g, "Ripple cancellation")
    label(q, 21, 281, sub("i", "L1") + sub(" + i", "L2"))
    line(q, (a, 281), (b, 281), GREEN, 1.4, "Sum current")
    label(q, 478, 281, sub("I", "O"), GREEN, 8.4)
    q = group(g, "Switching periods")
    arrow(q, (a, 296), (b + 12, 296), INK, 0.75, 4)
    label(q, b + 19, 296, "t")
    labels = [
        "0",
        sub("T", "S") + [(" / 2", 0)],
        sub("T", "S"),
        None,
        sub("2T", "S"),
        None,
        sub("3T", "S"),
    ]
    for x, title in zip(xs, labels):
        line(q, (x, 296), (x, 299), INK, 0.7, "Time tick")
        if title:
            label(q, x, 306, title)
    label(q, 81, 324, "Ideal CCM     D = 0.5")
    label(q, 188, 324, sub("L", "1") + sub(" = L", "2") + [(" = L", 0)])
    label(q, 296, 324, "Phase shift = 180°")
    label(q, 428, 324, sub("Δ(i", "L1") + sub(" + i", "L2") + [(") = 0", 0)], GREEN, 8.4)


def interleaved():
    """Return a native, grouped two-phase buck diagram and timing chart."""
    prs, root = canvas(334)
    for idx, center in enumerate((126, 378)):
        _state(root, center, idx)
    _timing(group(root, "Interleaved operation at half duty"))
    return finish_deck(prs)


if __name__ == "__main__":
    interleaved().save("interleaved.pptx")
