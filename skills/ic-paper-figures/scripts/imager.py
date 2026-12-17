"""Stacked CMOS sensor concept. Single selected 4T pixel and column CDS.

Illustrative floorplan, no process dimensions. Row select stays high
through readout. Switches sample the settled reset and signal levels.
The ideal follower is linear with gain A_SF. Complete charge transfer,
negligible sampling kickback, no time-varying noise, Q_sig >= 0.
"""

from symbols import (
    BLUE,
    ORANGE,
    INK,
    WHITE,
    arrow,
    canvas,
    cap,
    circle,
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
    rgb,
)

TITANIUM = "23395F"
COBALT = "2352B7"
COPPER = "D06A18"


def cds(q_sig, c_fd, gain=1.0):
    """Reset minus signal in volts for positive collected charge magnitude."""
    if q_sig < 0 or c_fd <= 0 or gain <= 0:
        raise ValueError("use a nonnegative charge and positive capacitance and gain")
    return gain * q_sig / c_fd


def plate(g, pts, fill, edge=WHITE, width=0.42, name="Facet"):
    obj = path(g, pts, edge, width, name, True)
    obj.fill.fore_color.rgb = rgb(fill)
    return obj


def plane(g, y, depth, top, left, right, title):
    def pt(i, j, dy=0):
        return (108 + 10.8 * (i - j), y + 3.96 * (i + j) + dy)

    a, b, c, d = pt(0, 0), pt(8, 0), pt(8, 8), pt(0, 8)
    plate(g, [a, b, c, d], top, TITANIUM, 0.66, title)
    plate(g, [d, c, pt(8, 8, depth), pt(0, 8, depth)], left, TITANIUM, 0.65)
    plate(g, [b, c, pt(8, 8, depth), pt(8, 0, depth)], right, TITANIUM, 0.65)
    return pt


def tile(g, p, i, j, u, v, color, edge=WHITE, w=0.37):
    plate(g, [p(i, j), p(u, j), p(u, v), p(i, v)], color, edge, w, "Die region")


def stack(root):
    g = group(root, "Readout die / column circuits")
    p = plane(g, 183, 11, "DBE6F6", "6F8FB9", "394F76", "Column readout die")
    for edge in (0, 8):
        dashed(g, p(edge, 8, -142), p(edge, 8, -3), "9DACBF", 0.55)
    dashed(g, p(8, 0, -142), p(8, 0, -3), "9DACBF", 0.55)
    for n in range(16):
        i = 0.34 + n * 0.46
        for j, v, col in [(0.35, 2.27, "90A9D6"), (2.37, 4.18, "526FA6"), (4.28, 5.7, "244D99")]:
            tile(g, p, i, j, i + 0.4, v, col)
        tile(g, p, i, 5.73, i + 0.4, 5.96, "E9A15C")
    for k, col in enumerate(["243963", "556F9C", "7795BB"]):
        tile(g, p, 0.35 + k * 2.47, 6.12, 2.73 + k * 2.47, 7.64, col)
        for j in range(4):
            line(
                g,
                p(0.58 + k * 2.47, 6.4 + j * 0.28),
                p(2.47 + k * 2.47, 6.4 + j * 0.28),
                "A7C2E6",
                0.4,
            )
    g = group(root, "Cu interconnect field")
    p = plane(g, 108, 4, "FFF0DA", "E1A663", "B9753D", "Bond interface")
    for i in range(8):
        for j in range(8):
            u, v = i + 0.21, j + 0.21
            tile(g, p, u, v, u + 0.58, v + 0.58, "E99A40", "A65818", 0.42)
    g = group(root, "Pixel tile / highlighted column")
    p = plane(g, 32, 9, "DDEBFF", "4777C9", "254990", "Pixel die")
    for i in range(8):
        for j in range(8):
            u, v = i + 0.06, j + 0.06
            tile(
                g,
                p,
                u,
                v,
                u + 0.88,
                v + 0.88,
                "4578DC" if i == 4 else ("90B8F5" if (i + j) % 2 else "B8D6FF"),
                "F8FBFF",
            )
            tile(
                g,
                p,
                u + 0.19,
                v + 0.19,
                u + 0.69,
                v + 0.69,
                "1D49B0" if i == 4 else "E3F0FF",
                "EAF5FF",
                0.22,
            )
    tile(g, p, 4.04, 3.05, 4.96, 3.95, "FFBD67", COPPER, 0.77)
    for i in range(3):
        x = 77 + 14 * i
        arrow(g, (x, 19), (x + 15, 55), ORANGE, 1.24, 5)
    label(g, 98, 8, "Incident light", ORANGE)
    # Leaders meet a physical region at the edge of each plane.
    for x, y, words, coords in [
        (44, 34, "Pixel array", [(66, 34), (73, 34), (84, 53)]),
        (166, 113, "Cu bonds", [(146, 113), (133, 113), (121, 129)]),
        (51, 187, "Readout die", [(80, 187), (84, 187), (96, 202)]),
    ]:
        label(g, x, y, words)
        route(g, coords, INK, 0.62)
        dot(g, *coords[-1])
    label(g, 108, 273, "(a)  Stacked image sensor", size=8.4)


def pixel(root):
    g = group(root, "Selected 4T pixel")
    # Four-terminal diagram uses body-implicit MOS symbols.
    line(g, (277, 18), (345, 18), INK, 1.45, "Supply rail")
    label(g, 311, 8, sub("V", "DD"))
    for xx in [286, 336]:
        line(g, (xx, 18), (xx, 32))
        dot(g, xx, 18)
    fet(g, 286, 40, False, -1)
    fet(g, 336, 40, False, -1)
    line(g, (286, 48), (286, 66))
    route(g, [(286, 66), (311, 66), (311, 40), (321, 40)])
    line(g, (271, 40), (261, 40))
    circle(g, 261, 40)
    label(g, 265, 26, "RST")
    label(g, 297, 39, sub("M", "RST"))
    label(g, 349, 39, sub("M", "SF"))
    dot(g, 286, 66)
    label(g, 301, 58, "FD", BLUE)
    # TX on the left, bright active pixel above the grounded anode.
    fet(g, 251, 66, False, -1, True, reverse=True)
    line(g, (259, 66), (286, 66))
    line(g, (243, 66), (229, 66))
    line(g, (251, 51), (251, 36))
    circle(g, 251, 36)
    label(g, 238, 36, "TX")
    label(g, 245, 88, sub("M", "TX"))
    label(g, 268, 84, "e⁻", ORANGE)
    arrow(g, (237, 76), (274, 76), ORANGE, 1.14, 4.4)
    line(g, (229, 66), (229, 90))
    path(g, [(223, 100), (235, 100), (229, 90), (223, 100)], INK, 1.1, "Photodiode")
    line(g, (223, 90), (235, 90), INK, 1.22)
    for j in [0, 6]:
        arrow(g, (210 + j, 79), (218 + j, 88), ORANGE, 0.9, 3.2)
    label(g, 245, 100, "PPD")
    line(g, (229, 100), (229, 116))
    ground(g, 229, 116)
    cap(g, 286, 94)
    line(g, (286, 66), (286, 91.4))
    line(g, (286, 96.6), (286, 116))
    label(g, 300, 94, sub("C", "FD"))
    ground(g, 286, 116)
    fet(g, 336, 78, False, -1)
    line(g, (336, 48), (336, 70))
    line(g, (336, 86), (336, 105))
    route(g, [(336, 105), (369, 105)])
    line(g, (321, 78), (308, 78))
    circle(g, 308, 78)
    label(g, 295.8, 78, "SEL")
    label(g, 350, 78, sub("M", "SEL"))
    # A column electrode and bias sink serve both sampling branches.
    g = group(root, "Column bias and double sampling")
    source(g, 369, 124)
    line(g, (369, 105), (369, 114))
    line(g, (369, 134), (369, 140))
    ground(g, 369, 140)
    label(g, 385, 124, sub("I", "B"))
    route(g, [(369, 105), (369, 36), (395, 36)])
    line(g, (369, 105), (395, 105))
    dot(g, 369, 105)
    label(g, 384, 69, sub("V", "COL"), BLUE)
    for yy, suffix, col in [(36, "R", ORANGE), (105, "S", BLUE)]:
        s = group(g, "Hold / " + suffix)
        switch(s, 403, yy)
        label(s, 403, yy - 17, sub("Φ", suffix), col)
        line(s, (411, yy), (479, yy))
        circle(s, 479, yy)
        dot(s, 438, yy)
        cap(s, 438, yy + 23)
        line(s, (438, yy), (438, yy + 20.4))
        line(s, (438, yy + 25.6), (438, yy + 42))
        ground(s, 438, yy + 42)
        label(s, 451, yy + 23, sub("C", suffix))
        label(s, 490, yy, sub("V", suffix), col)
    label(g, 351, 155, "(b)  Pixel and column sampling", size=8.4)


def timing(root):
    g = group(root, "Row readout / SEL high")
    left, right = 242, 493
    for a, f in [(322, "FFF4E8"), (431, "ECF1FF")]:
        plate(
            g, [(a, 166), (a + 25, 166), (a + 25, 250), (a, 250)], f, f, 0.01, "Sampling aperture"
        )
    for x in [322, 347, 431, 456]:
        dashed(g, (x, 168), (x, 248), "B3BFCE", 0.49)
    for j, (name, a, b, c) in enumerate(
        [
            ("RST", 251, 286, INK),
            (sub("Φ", "R"), 322, 347, ORANGE),
            ("TX", 368, 393, INK),
            (sub("Φ", "S"), 431, 456, BLUE),
        ]
    ):
        y = 178 + j * 14
        label(g, 222, y - 4, name, c)
        route(g, [(left, y), (a, y), (a, y - 8), (b, y - 8), (b, y), (right, y)], c, 1.02)
    label(g, 222, 239, sub("V", "COL"), BLUE)
    path(
        g,
        [(242, 246), (251, 246), (263, 229), (368, 229), (383, 247), (493, 247)],
        BLUE,
        1.2,
        "Column voltage",
    )
    for a, b, y, txt, c in [(322, 347, 229, "R", ORANGE), (431, 456, 247, "S", BLUE)]:
        line(g, (a, y), (b, y), c, 1.94)
        circle(g, b, y, 1.9, c, c)
        label(g, b - 11, y + (9 if txt == "R" else -9), sub("V", txt), c)
    arrow(g, (242, 255), (492, 255), INK, 0.65, 4)
    label(g, 488, 263, "t")
    label(g, 351, 273, "(c)  Correlated double sampling  (SEL high)", size=8.4)


def imager():
    prs, g = canvas(284)
    stack(g)
    pixel(g)
    timing(g)
    return prs
