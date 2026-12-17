"""A differential LC oscillator, its coarse tuning bank and a noise example.

L is one uncoupled branch inductor. The midpoint and tuning input are
AC grounds in odd mode. C_V is an effective single-ended capacitance
including fixed node parasitics. The ideal switched capacitors close on a
logic one. MOS bodies are grounded. The cross-coupled active core is
assumed to overcome tank loss at startup. The assumed sinusoidal swing and
smooth current steering illustrate phase, not amplitude prediction.

SSB noise here is an independent synthetic spectrum at the selected carrier.
It sums frequency-to-the-minus-three, inverse-square, and flat terms in
linear power. Jitter follows from the two-sideband small-phase integral.
No measured or extracted performance is implied.
"""

from math import log10, sqrt, tanh, tau, sin

from plot_grid import draw_grid, reserve
from symbols import (
    BLUE,
    RED,
    ORANGE,
    INK,
    GREY,
    WHITE,
    annotate,
    arrow,
    block,
    canvas,
    cap,
    circle,
    coil,
    dashed,
    dot,
    fet,
    ground,
    group,
    label,
    line,
    path,
    route,
    source,
    sub,
    switch,
)

L = 2e-9
UNIT = 50e-15
CODE = 2
VCTRL = 0.6
VDD = 1.2
BAND = (1e5, 1e7)
# f in Hz, relative SSB power per hertz.
TERMS = (1e5, 1.0, 1e-16)


def capacitance(v, code):
    """Single-ended tuning model in farads, 0 <= v <= 1.2 V."""
    if code not in range(4) or not 0 <= v <= VDD:
        raise ValueError("use a 2-bit code and a tuning voltage within the supply")
    u = v - 0.6
    return (410 - 52 * tanh(2.6 * u) - 17 * u) * 1e-15 + code * UNIT


def frequency(v=VCTRL, code=CODE):
    return 1 / (tau * sqrt(L * capacitance(v, code)))


def gain(v=VCTRL, code=CODE):
    """Local derivative of frequency with respect to voltage in Hz/V."""
    slope = -1e-15 * (52 * 2.6 * (1 - tanh(2.6 * (v - 0.6)) ** 2) + 17)
    return -0.5 * frequency(v, code) * slope / capacitance(v, code)


def steering(t):
    """Instantaneous idealized vP, vN, i1/IB and i2/IB at time t in seconds."""
    u = 0.30 * sin(tau * frequency() * t)
    # The right transistor receives vP, the left transistor vN.
    d = tanh(2 * u / 0.18)
    return VDD + u, VDD - u, (1 - d) / 2, (1 + d) / 2


def ssb(offset):
    if offset <= 0:
        raise ValueError("offset must be positive")
    a, b, c = TERMS
    return a / offset**3 + b / offset**2 + c


def jitter(low=BAND[0], high=BAND[1]):
    """Closed-form RMS time jitter, seconds."""
    if not 0 < low < high:
        raise ValueError("check integration limits")
    a, b, c = TERMS
    power = a / 2 * (low**-2 - high**-2) + b * (1 / low - 1 / high) + c * (high - low)
    return sqrt(2 * power) / (tau * frequency())


def _bank(g, left):
    """Matched binary shunt cells on one output."""
    sign = 1 if left else -1
    for i in (0, 1):
        x = 128 - sign * (77 + 30 * i)
        cell = group(g, f"Bit {i} / switched tank capacitance")
        dot(cell, x, 85)
        line(cell, (x, 85), (x, 102.4))
        cap(cell, x, 105)
        line(cell, (x, 107.6), (x, 121))
        # The switch blade opens outward on both sides of the drawing.
        if left:
            switch(cell, x, 129, closed=bool(CODE & (1 << i)), vertical=True)
        else:
            line(
                cell, (x, 121), (x + (0 if CODE & (1 << i) else 8), 137), INK, 1.12, "Switch blade"
            )
            for y in (121, 137):
                circle(cell, x, y, 1.53, WHITE, INK, "Contact")
        label(cell, x + sign * 13, 105, sub("2C" if i else "C", "U"))
        label(cell, x + sign * 10, 129, sub("b", str(i)))
        line(cell, (x, 137), (x, 147))
        ground(cell, x, 147)


def _tank(root):
    g = group(root, "(a) Cross-coupled oscillator")
    label(g, 128, 8, "(a)  Cross-coupled LC oscillator", size=8.4)
    label(g, 128, 22, sub("V", "DD"))
    line(g, (121, 30), (135, 30), INK, 1.45, "Supply rail")
    line(g, (128, 30), (128, 39))
    dot(g, 128, 39)
    label(g, 34, 27, f"L = {L * 1e9:.0f} nH")
    label(g, 34, 40, sub("C", "U") + [(f" = {UNIT * 1e15:.0f} fF", 0)])
    label(g, 222, 27, sub("V", "DD") + [(f" = {VDD:g} V", 0)])
    label(g, 222, 40, [("D = 2b", 0), ("1", 1), (" + b", 0), ("0", 1)])
    line(g, (128, 57), (128, 69))
    circle(g, 128, 57)
    label(g, 128, 49, sub("V", "T"), BLUE)
    dot(g, 128, 69)
    for s in (-1, 1):
        left = s == -1
        x = 128 + s * 48
        key = "P" if left else "N"
        idx = 1 if left else 2
        color = BLUE if left else RED
        opposite = RED if left else BLUE
        q = group(g, "Resonator " + key)
        coil(q, 128 + s * 24, 39)
        line(q, (128, 39), (128 + s * 8, 39))
        line(q, (128 + s * 40, 39), (x, 39))
        label(q, 128 + s * 24, 27, "L")
        line(q, (x, 39), (x, 122))
        dot(q, x, 69)
        cap(q, 128 + s * 24, 69, vertical=False)
        line(q, (128, 69), (128 + s * 21.4, 69))
        line(q, (x, 69), (128 + s * 26.6, 69))
        arrow(q, (128 + s * 33, 77), (128 + s * 15, 61), INK, 0.8, 3.6)
        label(q, 128 + s * 33, 57, sub("C", "V"))
        dot(q, x, 85)
        line(q, (x, 85), (128 + s * 120, 85))
        circle(q, 128 + s * 120, 85)
        label(q, 128 + s * 112, 76, sub("v", key), color)
        # A local phase cue is sampled from the same trace as panel (c).
        xstart = 15 if left else 193
        dashed(q, (xstart, 60), (xstart + 48, 60), "BBBBBB", 0.48)
        cue = [
            (xstart + 0.4 * i, 60 - (steering(i / 80 / frequency())[idx - 1] - VDD) * 25)
            for i in range(121)
        ]
        path(q, cue, color, 1.02, "Output polarity")
        _bank(group(g, "Capacitor bank " + key), left)

        q = group(g, "M" + str(idx) + " / drain " + key)
        pins = fet(q, x, 130, False, -s)
        assert pins["D"] == (x, 122)
        label(q, x + s * 10, 139, sub("M", str(idx)))
        # At the crossing no junction is present. Both gate wires end in
        # 17 pt horizontal stubs. Each drain drives the other gate.
        dot(q, x, 95)
        route(q, [(x, 95), (128 + s * 33, 95), (128 - s * 16, 130), (128 - s * 33, 130)])
        route(q, [pins["S"], (x, 151), (128, 151)])
        annotate(q, (x - s * 7, 102), (x - s * 7, 117), "current", opposite)
        label(q, x - s * 16, 111, sub("i", str(idx)), opposite)
    dot(g, 128, 151)
    line(g, (128, 151), (128, 155))
    source(g, 128, 165)
    line(g, (128, 175), (128, 179))
    ground(g, 128, 179)
    label(g, 146, 165, sub("I", "B"))
    label(
        g,
        51,
        169,
        [("b", 0), ("1", 1), (f" = {CODE // 2}      b", 0), ("0", 1), (f" = {CODE % 2}", 0)],
    )
    label(g, 207, 169, [(f"D = {CODE}     V", 0), ("T", 1), (f" = {VCTRL:g} V", 0)], BLUE)


def _plot(g, bounds, xticks, yticks, xname, yname):
    x1, y1, x2, y2 = bounds
    draw_grid(
        g,
        bounds,
        [p for p, _ in xticks],
        [p for p, _ in yticks],
        log_x=(3, 8) if xname == "Offset frequency (Hz)" else None,
    )
    for x, k in xticks:
        label(g, x, y2 + 9, k, size=7.1)
    for y, k in yticks:
        label(g, x1 - 12, y, k, size=7.1)
    path(g, [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)], INK, 0.96, "Frame")
    label(g, x1 - 31, (y1 + y2) / 2, yname).rotation = 270
    label(g, (x1 + x2) / 2, y2 + 22, xname)


def _code_marker(q, x, y, code, ink):
    # Match the three unselected codes to their keys even in monochrome print.
    if code == 0:
        circle(q, x, y, 1.6, WHITE, ink, "Tuning sample")
    elif code == 1:
        block(q, x - 1.4, y - 1.4, 2.8, 2.8, c=ink)
    elif code == 3:
        path(
            q,
            [(x, y - 2), (x + 1.8, y + 1.4), (x - 1.8, y + 1.4)],
            ink,
            0.25,
            "Tuning sample",
            True,
        )


def _tuning(root):
    g = group(root, "(b) Coarse codes and continuous tuning")
    label(g, 382, 8, "(b)  Coarse and fine tuning", size=8.4)

    def x(v):
        return 295 + 150 * v

    def y(f):
        return 159 - 67.5 * (f * 1e-9 - 4.4)

    _plot(
        g,
        (295, 24, 475, 159),
        [(x(v), f"{v:g}") for v in [0, 0.3, 0.6, 0.9, 1.2]],
        [(y(k * 1e9), f"{k:.1f}") for k in [4.4, 4.8, 5.2, 5.6, 6.0, 6.4]],
        sub("V", "T") + [(" (V)", 0)],
        sub("f", "0") + [(" (GHz)", 0)],
    )
    reserve(g, 324, 52, 46, 45, legend=True)
    reserve(g, 435, 146, 70, 20)
    for code in range(4):
        q = group(g, f"D = {code}")
        c = BLUE if code == CODE else GREY
        pts = [(x(t / 100), y(frequency(t / 100, code))) for t in range(121)]
        weight = 1.4 if code == CODE else 1.0
        path(q, pts, c, weight, "Tuning curve")
        for u, v in pts[10::20]:
            _code_marker(q, u, v, code, c)
        row = 35.5 + 11 * code
        line(q, (305, row), (320, row), c, weight, "Key")
        _code_marker(q, 312.5, row, code, c)
        label(q, 333, row, f"D = {code}", c)
    f = frequency()
    x0, y0 = x(VCTRL), y(f)
    dashed(g, (x0, y0), (x0, 159), BLUE)
    label(g, 435, 141, sub("f", "0") + [(f" = {f * 1e-9:.3f} GHz", 0)], BLUE)
    label(g, 435, 151, sub("K", "VCO") + [(f" = {gain() * 1e-6:.0f} MHz/V", 0)], BLUE)
    slope = gain()
    dashed(
        g,
        (x(VCTRL - 0.48), y(f - 0.48 * slope)),
        (x(VCTRL + 0.48), y(f + 0.48 * slope)),
        INK,
        0.60,
    )
    circle(g, x0, y0, 2.35, ORANGE, INK, "Selected operating point")


def _waveforms(root):
    g = group(root, "(c) Idealized outputs and normalized drain currents")
    label(g, 128, 198, "(c)  Differential swing and current steering", size=8.4)
    start = 36
    stop = 245

    def x(t):
        return start + (stop - start) * t / 500

    for j in range(6):
        t = j * 100
        u = x(t)
        label(g, u, 331, str(t), size=7.1)
    label(g, (start + stop) / 2, 344, "Time (ps)")
    for k in (0, 1):
        y = 244 + 53 * k
        draw_grid(
            g,
            (start, y - 25, stop, y + 25),
            [x(i * 100) for i in range(6)],
            [y - 17, y, y + 17],
            transient=True,
        )
        path(
            g,
            [(start, y - 25), (stop, y - 25), (stop, y + 25), (start, y + 25), (start, y - 25)],
            INK,
            0.96,
            "Frame",
        )
        for j, tick in enumerate(["1.5", "1.2", "0.9"] if k == 0 else ["1", "0.5", "0"]):
            label(g, 26, y + (j - 1) * 17, tick, size=7.1)
        label(g, 9, y, "Output (V)" if k == 0 else sub("i / I", "B")).rotation = 270
    for v in (236, 252, 305, 289):
        reserve(g, 57, v, 11)
    for index in (0, 1, 2, 3):
        voltage = index < 2
        c = BLUE if index in (0, 3) else RED
        q = group(g, ["Output P", "Output N", "Left transistor", "Right transistor"][index])
        pts = []
        for t in range(501):
            u = steering(t * 1e-12)[index]
            y = 244 - (u - VDD) / 0.30 * 17 if voltage else 297 - (u - 0.5) * 34
            pts.append((x(t), y))
        path(q, pts, c, 1.06, "Illustrative time trace")
    for txt, u, v, c in [
        (sub("v", "P"), 57, 236, BLUE),
        (sub("v", "N"), 57, 252, RED),
        (sub("i", "1"), 57, 305, RED),
        (sub("i", "2"), 57, 289, BLUE),
    ]:
        label(g, u, v, txt, c)
    T = 1e12 / frequency()
    p = x(T * 0.25)
    q = x(T * 1.25)
    dashed(g, (p, 210), (p, 225))
    dashed(g, (q, 210), (q, 225))
    annotate(g, (p, 211), (q, 211), "dimension")
    label(g, q + 39, 211, sub("T", "0") + [(f" = {T:.1f} ps", 0)])


def _noise(root):
    g = group(root, "(d) SSB phase noise and integrated RMS jitter")
    label(g, 382, 198, "(d)  Modeled SSB phase noise", size=8.4)

    def x(off):
        return 295 + 39 * (log10(off) - 3)

    def y(level):
        return 322 - (level + 170) * 106 / 140

    a, b = map(x, BAND)
    path(g, [(a, 216), (b, 216), (b, 322), (a, 322)], "F2F6FF", 0.1, "Integration band", True)
    _plot(
        g,
        (295, 216, 490, 322),
        [(x(10**i), t) for i, t in enumerate(["1 k", "10 k", "100 k", "1 M", "10 M", "100 M"], 3)],
        [(y(v), str(v).replace("-", "−")) for v in range(-170, -29, 20)],
        "Offset frequency (Hz)",
        "Phase noise (dBc/Hz)",
    )
    for p in [a, b]:
        dashed(g, (p, 216), (p, 322), GREY)
    ref = 10 * log10(ssb(1e6))
    u, v = x(1e6), y(ref)
    reserve(g, 315, 269, 26)
    reserve(g, 391, 300, 26)
    reserve(g, u + 40, v - 16, 56)
    reserve(g, (a + b) / 2, 225, 66)
    reserve(g, (a + b) / 2, 252, 57)
    # Individual asymptotes expose the slope change around the
    # equal-power corner. Show only the portions below the dominant term.
    corner = TERMS[0] / TERMS[1]
    cross = (x(corner), y(10 * log10(TERMS[1] / corner**2)))
    for off, coeff, exponent in [(1e3, TERMS[1], 2), (1e7, TERMS[0], 3)]:
        dashed(g, cross, (x(off), y(10 * log10(coeff / off**exponent))), INK, 0.65)
    # The leaders terminate on the lower-power term itself. They must
    # not point to the combined spectrum or the 1 MHz operating point.
    for text, pos, origin, exponent, coeff, offset in [
        ("1 / Δf²", (315, 269), (318, 263), 2, TERMS[1], 5e3),
        ("1 / Δf³", (391, 300), (400, 295), 3, TERMS[0], 7e5),
    ]:
        label(g, *pos, text)
        point = (x(offset), y(10 * log10(coeff / offset**exponent)))
        arrow(g, origin, point, INK, 0.62, 3.4)
    data = []
    for i in range(301):
        f = 10 ** (3 + i / 60)
        data.append((x(f), y(10 * log10(ssb(f)))))
    path(g, data, BLUE, 1.27, "SSB noise model")
    arrow(g, (u + 15, v - 13), (u + 1.5, v - 1.5), INK, 0.62, 3.4)
    circle(g, u, v, 2.15, ORANGE, INK, "Noise density at 1 MHz")
    label(g, u + 40, v - 16, f"−{abs(ref):.1f} dBc/Hz", BLUE)
    annotate(g, (a, 238), (b, 238), "dimension")
    label(g, (a + b) / 2, 225, f"{BAND[0] / 1e3:g} kHz – {BAND[1] / 1e6:g} MHz")
    label(g, (a + b) / 2, 252, sub("σ", "t") + [(f" = {1e15 * jitter():.0f} fs rms", 0)], BLUE)


def vco():
    deck, root = canvas(352)
    _tank(root)
    _tuning(root)
    _waveforms(root)
    _noise(root)
    return deck
