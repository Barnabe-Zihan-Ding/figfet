"""Two-stage OTA with net-checked drawing and an analytic two-node model."""

import math
from plot_grid import draw_grid, reserve
from symbols import (
    INK,
    WHITE,
    signal_path,
    BLUE,
    RED,
    group,
    canvas,
    fet,
    label,
    sub,
    line,
    dot,
    cap,
    ground,
    circle,
    path,
    resistor,
    source,
)
from draw_examples import wiring


GM1, GM2 = 1e-4, 1e-3
G1, G2 = 1 / 1e5, 1 / 5e4
C1, CL = 2e-13, 5e-12
MILLER = 2e-12


def transfer(f, cc):
    # Exact two-node model, including the right-half-plane zero.
    s = 2j * math.pi * f
    y1, y2 = G1 + s * C1, G2 + s * CL
    return GM1 * (GM2 - s * cc) / (y1 * y2 + s * cc * (y1 + y2 + GM2))


def poles(cc):
    """Positive frequencies of the negative real poles, in Hz. Cc is in F."""
    if cc < 0:
        raise ValueError("choose a nonnegative Miller capacitance")
    a = C1 * CL + cc * (C1 + CL)
    b = G1 * CL + G2 * C1 + cc * (G1 + G2 + GM2)
    c = G1 * G2
    # The product of the roots avoids cancellation in the slower pole.
    fast = (b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    return c / (a * fast) / (2 * math.pi), fast / (2 * math.pi)


def topology():
    nets = {
        "dd": "VDD.L VDD.R M3.S M4.S M7.S",
        "minus": "IN- M1.G",
        "plus": "IN+ M2.G",
        "mirror": "M1.D M3.D M3.G M4.G",
        "x": "M2.D M4.D M6.G CC.L",
        "tail": "M1.S M2.S M5.D",
        "bn": "BN M5.G",
        "bp": "BP M7.G",
        "out": "M6.D M7.D CC.R CL.H OUT",
        "g5": "M5.S G5",
        "g6": "M6.S G6",
        "gl": "CL.L GL",
    }
    expected = {p: n for n, items in nets.items() for p in items.split()}
    pins = {
        "VDD.L": [41, 18],
        "VDD.R": [222, 18],
        "IN-": [10, 100],
        "IN+": [166, 100],
        "CC.L": [196, 72],
        "CC.R": [202, 72],
        "CL.H": [251, 115],
        "CL.L": [251, 121],
        "G5": [88, 160],
        "G6": [217, 160],
        "GL": [251, 160],
        "OUT": [263, 72],
        "BN": [44, 138],
        "BP": [175, 40],
    }
    return dict(
        expected=expected,
        pins=pins,
        rails=[[[41, 18], [222, 18]]],
        wires=[
            [[41, 18], [222, 18]],
            [[46, 18], [46, 32]],
            [[130, 18], [130, 32]],
            [[217, 18], [217, 32]],
            [[46, 48], [46, 92]],
            [[61, 40], [115, 40]],
            [[46, 58], [88, 58], [88, 40]],
            [[130, 48], [130, 92]],
            [[130, 72], [196, 72]],
            [[181, 72], [181, 126], [202, 126]],
            [[202, 72], [263, 72]],
            [[217, 48], [217, 118]],
            [[251, 72], [251, 115]],
            [[251, 121], [251, 160]],
            [[217, 134], [217, 160]],
            [[175, 40], [202, 40]],
            [[46, 108], [46, 117], [130, 117], [130, 108]],
            [[88, 117], [88, 130]],
            [[88, 146], [88, 160]],
            [[10, 100], [31, 100]],
            [[145, 100], [166, 100]],
            [[44, 138], [73, 138]],
        ],
        dots=[
            [46, 18],
            [130, 18],
            [217, 18],
            [46, 58],
            [88, 40],
            [130, 72],
            [181, 72],
            [217, 72],
            [251, 72],
            [88, 117],
        ],
    )


def ota():
    prs, g = canvas(326)
    q = group(g, "(a) Two-stage OTA")
    s = topology()
    for i, (x, y, z, p) in enumerate(
        [
            (46, 100, -1, 0),
            (130, 100, 1, 0),
            (46, 40, 1, 1),
            (130, 40, -1, 1),
            (88, 138, -1, 0),
            (217, 126, -1, 0),
            (217, 40, -1, 1),
        ],
        1,
    ):
        pins = fet(group(q, "M" + str(i)), x, y, bool(p), z)
        s["pins"].update({"M%d.%s" % (i, k): list(v) for k, v in pins.items()})
        label(q, x - z * 13, y, sub("M", str(i)))
    wiring(q, s)
    for key, tag, x, y in [
        ("IN-", "IN−", 18, 89),
        ("IN+", "IN+", 163, 91),
        ("BN", "BN", 44, 128),
        ("BP", "BP", 175, 29),
        ("OUT", "O", 260, 62),
    ]:
        circle(q, *s["pins"][key])
        label(q, x, y, sub("V", tag))
    for x in (88, 217, 251):
        ground(q, x, 160)
    label(q, 131, 8, sub("V", "DD"))
    label(q, 140, 80, sub("V", "X"))
    for x in (196, 202):
        line(q, (x, 65), (x, 79), BLUE, 1.38, "Compensation plate")
    label(q, 199, 86, sub("C", "C"), BLUE)
    for y in (115, 121):
        line(q, (244, y), (258, y), INK, 1.38, "Load plate")
    label(q, 240, 107, sub("C", "L"))
    signal_path(q, [(208, 61), (138, 61)], BLUE)
    label(q, 173, 52, "Miller feedback", BLUE)
    label(q, 134, 179, "(a)  Miller-compensated OTA", size=8.6)
    q = group(g, "(b) Two-node model")
    for x in (292, 371, 476):
        source_mode = x == 292
        if source_mode:
            source(q, x, 60, True)
        else:
            cap(q, x, 60)
        d = 10 if source_mode else 2.6
        line(q, (x, 35), (x, 60 - d))
        line(q, (x, 60 + d), (x, 87))
        ground(q, x, 87)
    for x in [335, 445]:
        resistor(q, x, 60)
        line(q, (x, 35), (x, 47))
        line(q, (x, 73), (x, 87))
        ground(q, x, 87)
        dot(q, x, 35)
    source(q, 411, 60, True)
    line(q, (411, 35), (411, 50))
    line(q, (411, 70), (411, 87))
    ground(q, 411, 87)
    for x in (371, 411, 476):
        dot(q, x, 35)
    line(q, (292, 35), (388.4, 35))
    line(q, (393.6, 35), (493, 35))
    circle(q, 493, 35)
    cap(q, 391, 35, False, BLUE)
    for x, y, a, b, c in [
        (335, 25, "V", "X", INK),
        (391, 20, "C", "C", BLUE),
        (488, 24, "V", "O", INK),
        (348, 59, "R", "1", INK),
        (383, 59, "C", "1", INK),
        (458, 59, "R", "2", INK),
        (488, 59, "C", "L", INK),
    ]:
        label(q, x, y, sub(a, b), c)
    label(q, 313, 76, sub("G", "m1") + sub("V", "id"), size=7.1)
    label(q, 429, 76, sub("G", "m2") + sub("V", "X"), size=7.1)
    _equation(q)
    label(q, 391, 179, "(b)  Small-signal model", size=8.5)
    _magnitude(group(g, "(c) Open-loop magnitude"))
    _splitting(group(g, "(d) Pole splitting"))
    return prs, s


def _equation(g):
    label(g, 314, 117, "A(s) =")
    label(
        g,
        410,
        108,
        [*sub("G", "m1"), *sub(" (G", "m2"), *sub(" − sC", "C"), (")", False)],
    )
    line(g, (341, 117), (479, 117), INK, 0.72, "Fraction")
    label(
        g,
        410,
        126,
        [
            *sub("Y", "1"),
            *sub("Y", "2"),
            *sub(" + sC", "C"),
            *sub(" (Y", "1"),
            *sub(" + Y", "2"),
            *sub(" + G", "m2"),
            (")", False),
        ],
    )
    label(
        g,
        391,
        140,
        [
            *sub("Y", "1"),
            *sub(" = 1/R", "1"),
            *sub(" + sC", "1"),
            *sub("         Y", "2"),
            *sub(" = 1/R", "2"),
            *sub(" + sC", "L"),
        ],
    )
    label(
        g,
        391,
        152,
        [*sub("G", "m1"), *sub(" = 0.1 mS         G", "m2"), (" = 1 mS", False)],
    )

    label(
        g,
        391,
        164,
        [*sub("R", "1"), *sub(" = 100 kΩ          R", "2"), (" = 50 kΩ", False)],
    )


def _axes(g, left, right, xticks, yticks, log_x=None):
    draw_grid(
        g,
        (left, 207, right, 282),
        [x for x, _ in xticks],
        [y for y, _ in yticks],
        log_x=log_x,
    )
    for x, tag in xticks:
        label(g, x, 291, tag, size=7.1)
    for y, tag in yticks:
        label(g, left - 13, y, tag, size=7.1)
    path(
        g,
        [(left, 207), (right, 207), (right, 282), (left, 282), (left, 207)],
        INK,
        0.96,
        "Axes",
    )


def _magnitude(g):
    def x(z):
        return 26 + (z - 3) * 43

    def y(db):
        return 207 + (60 - db) * 75 / 80

    _axes(
        g,
        x(3),
        x(8),
        [(x(i + 3), tag) for i, tag in enumerate(["1k", "10k", "100k", "1M", "10M", "100M"])],
        [(y(v), str(v).replace("-", "−")) for v in (-20, 0, 20, 40, 60)],
        log_x=(3, 8),
    )
    line(g, (x(3), y(0)), (x(8), y(0)), INK, 0.54, "Unity gain")
    label(g, 133, 197, "Gain (dB)")
    reserve(g, 63, 265, 64, 24, legend=True)
    for cc, c, yy, legend in [
        (0, RED, 259.5, " = 0"),
        (MILLER, BLUE, 270.5, " = 2 pF"),
    ]:
        xx = 65
        line(g, (xx - 29, yy), (xx - 14, yy), c, 1.14, "Key")
        label(g, xx + 7, yy, sub("C", "C") + [(legend, False)], c)
        points = []
        for i in range(301):
            z = 3 + i / 60
            db = 20 * math.log10(abs(transfer(10**z, cc)))
            if db < -20:
                x1, y1 = points[-1]
                points.append((x1 + (x(z) - x1) * (y(-20) - y1) / (y(db) - y1), y(-20)))
                break
            points.append((x(z), y(db)))
        path(g, points, c, 1.15, "Open-loop gain")
        for f in poles(cc):
            db = 20 * math.log10(abs(transfer(f, cc)))
            if db > -20:
                circle(g, x(math.log10(f)), y(db), 2, WHITE, c, "Pole frequency")
    label(g, 133, 305, "Frequency (Hz)")
    label(g, 133, 318, "(c)  Open-loop response", size=8.5)


def _splitting(g):
    def x(cc):
        return 282 + 204 * cc / MILLER

    def y(f):
        return 207 + (8 - math.log10(f)) * 75 / 4

    _axes(
        g,
        x(0),
        x(MILLER),
        [(x(n * MILLER / 4), f"{n * 0.5:g}") for n in range(5)],
        [(y(10 ** (4 + n)), t) for n, t in enumerate(["10k", "100k", "1M", "10M", "100M"])],
    )
    label(g, 303, 197, "Pole (Hz)")
    label(
        g,
        415,
        197,
        [*sub("C", "1"), *sub(" = 0.2 pF       C", "L"), (" = 5 pF", False)],
    )
    for j in [0, 1]:
        reserve(g, 370, y(poles(MILLER / 2)[j]) + (14 if j else -16), 12)
        for cc in (0, MILLER):
            reserve(
                g,
                x(cc) + (26 if not cc else -25),
                y(poles(cc)[j]) + ((5 if j else 3) if not cc else (-10 if j == 0 else 14)),
                42,
            )
    for j in [0, 1]:
        pts = [(x(MILLER * i / 240), y(poles(MILLER * i / 240)[j])) for i in range(241)]
        path(g, pts, INK, 1.12, "Dominant pole" if j == 0 else "Second pole")
        for cc, col in [(0, RED), (MILLER, BLUE)]:
            f = poles(cc)[j]
            text = f"{f / 1e3:.1f} kHz" if f < 1e6 else f"{f / 1e6:.2f} MHz"
            circle(g, x(cc), y(f), 2.15, WHITE, col, "Pole frequency")
            label(
                g,
                x(cc) + (26 if not cc else -25),
                y(f) + ((5 if j else 3) if not cc else (-10 if j == 0 else 14)),
                text,
                col,
            )
        label(
            g,
            370,
            y(poles(MILLER / 2)[j]) + (14 if j else -16),
            sub("f", "2" if j else "1"),
        )
    label(g, 384, 305, sub("C", "C") + [(" (pF)", False)])
    label(g, 384, 318, "(d)  Pole splitting", size=8.5)
