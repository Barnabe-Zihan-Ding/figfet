"""Two-stage OTA with net-checked drawing and an analytic two-node model."""

import math
from symbols import (
    INK,
    BLUE,
    RED,
    GRID,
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


def transfer(f, cc):
    # Small-signal model in SI units. Only the indicated conductances and caps.
    s = 2j * math.pi * f
    g1, g2 = 1e-4, 1e-3
    y1, y2 = 1 / 1e5 + s * 2e-13, 1 / 5e4 + s * 5e-12
    return g1 * (g2 - s * cc) / (y1 * y2 + s * cc * (y1 + y2 + g2))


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
        "VDD.L": [41, 21],
        "VDD.R": [222, 21],
        "IN-": [10, 128],
        "IN+": [166, 128],
        "CC.L": [196, 88],
        "CC.R": [202, 88],
        "CL.H": [251, 159],
        "CL.L": [251, 165],
        "G5": [88, 215],
        "G6": [217, 215],
        "GL": [251, 215],
        "OUT": [263, 88],
        "BN": [44, 187],
        "BP": [175, 49],
    }
    return dict(
        expected=expected,
        pins=pins,
        rails=[[[41, 21], [222, 21]]],
        wires=[
            [[41, 21], [222, 21]],
            [[46, 21], [46, 41]],
            [[130, 21], [130, 41]],
            [[217, 21], [217, 41]],
            [[46, 57], [46, 120]],
            [[61, 49], [115, 49]],
            [[46, 73], [88, 73], [88, 49]],
            [[130, 57], [130, 120]],
            [[130, 88], [196, 88]],
            [[181, 88], [181, 176], [202, 176]],
            [[202, 88], [263, 88]],
            [[217, 57], [217, 168]],
            [[251, 88], [251, 159]],
            [[251, 165], [251, 215]],
            [[217, 184], [217, 215]],
            [[175, 49], [202, 49]],
            [[46, 136], [46, 157], [130, 157], [130, 136]],
            [[88, 157], [88, 179]],
            [[88, 195], [88, 215]],
            [[10, 128], [31, 128]],
            [[145, 128], [166, 128]],
            [[44, 187], [73, 187]],
        ],
        dots=[
            [46, 21],
            [130, 21],
            [217, 21],
            [46, 73],
            [88, 49],
            [130, 88],
            [181, 88],
            [217, 88],
            [251, 88],
            [88, 157],
        ],
    )


def ota():
    prs, g = canvas(267)
    q = group(g, "Two-stage OTA")
    s = topology()
    for i, (x, y, z, p) in enumerate(
        [
            (46, 128, -1, 0),
            (130, 128, 1, 0),
            (46, 49, 1, 1),
            (130, 49, -1, 1),
            (88, 187, -1, 0),
            (217, 176, -1, 0),
            (217, 49, -1, 1),
        ],
        1,
    ):
        pins = fet(group(q, "M" + str(i)), x, y, bool(p), z)
        s["pins"].update({"M%d.%s" % (i, k): list(v) for k, v in pins.items()})
        label(q, x - z * 13, y, sub("M", str(i)))
    wiring(q, s)
    for key, tag, x, y in [
        ("IN-", "IN−", 18, 117),
        ("IN+", "IN+", 158, 117),
        ("BN", "BN", 44, 177),
        ("BP", "BP", 175, 38),
        ("OUT", "O", 260, 78),
    ]:
        circle(q, *s["pins"][key])
        label(q, x, y, sub("V", tag))
    for x in (88, 217, 251):
        ground(q, x, 215)
    label(q, 131, 10, sub("V", "DD"))
    label(q, 142, 79, sub("V", "X"))
    for x in (196, 202):
        line(q, (x, 81), (x, 95), BLUE, 1.38, "Compensation plate")
    label(q, 199, 74, sub("C", "C"), BLUE)
    for y in (159, 165):
        line(q, (244, y), (258, y), INK, 1.38, "Load plate")
    label(q, 240, 151, sub("C", "L"))
    label(q, 134, 252, "(a)  Miller-compensated OTA", size=8.6)
    q = group(g, "Two-node model")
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
    label(q, 391, 105, "(b)  Small-signal model", size=8.5)
    q = group(g, "Open-loop magnitude")

    def xy(z, db):
        return 302 + (z - 3) * 37.4, 139 + (60 - db) * 0.88

    for z in range(3, 9):
        line(q, xy(z, 60), xy(z, -20), GRID, 0.37, "Grid")
        label(q, xy(z, 0)[0], 218, ["1k", "10k", "100k", "1M", "10M", "100M"][z - 3], size=7.1)
    for db in [-20, 0, 20, 40, 60]:
        line(q, xy(3, db), xy(8, db), INK if db == 0 else GRID, 0.5, "Grid")
        label(q, 291, xy(3, db)[1], str(db).replace("-", "−"), size=7.1)
    path(
        q,
        [xy(z, v) for z, v in [(3, 60), (8, 60), (8, -20), (3, -20), (3, 60)]],
        INK,
        0.65,
        "Axes",
    )
    label(q, 319, 128, "Gain (dB)", size=7.5)
    for cc, c, x, legend in [(0, RED, 387, " = 0"), (2e-12, BLUE, 454, " = 2 pF")]:
        line(q, (x - 24, 128), (x - 12, 128), c, 1.08, "Key")
        label(q, x + 7, 128, sub("C", "C") + [(legend, 0)], c, 7.4)
        pts = []
        for i in range(251):
            z = 3 + i / 50
            db = 20 * math.log10(abs(transfer(10**z, cc)))
            if db < -20:
                x1, y1 = pts[-1]
                x2, y2 = xy(z, db)
                floor = xy(z, -20)[1]
                pts.append((x1 + (x2 - x1) * (floor - y1) / (y2 - y1), floor))
                break
            pts.append(xy(z, db))
        path(q, pts, c, 1.14, "Open-loop gain")
    label(q, 396, 231, "Frequency (Hz)", size=7.65)
    label(q, 394, 252, "(c)  Open-loop response", size=8.6)
    return prs, s
