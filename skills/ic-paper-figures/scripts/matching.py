"""Conceptual sensor-ADC floorplan and idealized common-centroid placement."""

from symbols import (
    BLUE,
    GREY,
    GRID,
    INK,
    ORANGE,
    WHITE,
    canvas,
    group,
    label,
    sub,
    block,
    line,
    dashed,
    annotate,
)
from colors import VECTOR, DATA

CENTROID = ("ABBA", "BAAB", "BAAB", "ABBA")
SPLIT = ("AABB",) * 4
PITCH = 10


def center(rows, tag):
    """Position of the unit centroid in micrometres from the outer dummy edge."""
    xy = [
        ((j + 1.5) * PITCH, (i + 1.5) * PITCH)
        for i, row in enumerate(rows)
        for j, name in enumerate(row)
        if name == tag
    ]
    return tuple(sum(axis) / len(axis) for axis in zip(*xy))


def _array(g, x, rows, title):
    q = group(g, title)
    label(q, x + 58, 11, title, size=8.4)
    for j in range(6):
        for i in range(6):
            dummy = i in (0, 5) or j in (0, 5)
            tag = "D" if dummy else rows[i - 1][j - 1]
            fill = {"A": DATA["annotation"]["active"][1:], "B": "F9C49A", "D": WHITE}[tag]
            edge = GREY if dummy else INK
            block(q, x + 2 + 19 * i, 31 + 19 * j, 17, 17, c=edge, fill=fill)
            label(q, x + 10.5 + 19 * i, 39.5 + 19 * j, tag, {"A": BLUE, "B": INK, "D": GREY}[tag])
    a, b = [center(rows, t) for t in "AB"]
    delta = abs(b[0] - a[0])
    for tag, t in zip(("A", "B"), (a, b)):
        pos = x + 1 + 1.9 * t[0]
        if delta or tag == "A":
            dashed(q, (pos, 145), (pos, 161), INK, 0.55)
    if delta:
        annotate(q, (x + 1 + 1.9 * a[0], 156), (x + 1 + 1.9 * b[0], 156), "dimension")
    else:
        label(q, x + 82, 155, sub("x", "A") + sub(" = x", "B"), VECTOR["cancellation"])
    label(
        q,
        x + 58,
        173,
        sub("Δx", "AB") + [(f" = {delta:g} µm", 0)],
        VECTOR["cancellation"] if not delta else INK,
    )
    label(q, x + 58, 189, sub("Δy", "AB") + [(f" = {abs(b[1] - a[1]):g} µm", 0)])


def matching():
    prs, g = canvas(223)
    q = group(g, "Conceptual mixed-signal floorplan")
    label(q, 121, 7, "(a)  Illustrative ADC floorplan", size=8.4)
    x0, y0, w, h = 28, 36, 190, 152
    block(q, x0, y0, w, h)
    annotate(q, (x0, 26), (x0 + w, 26), "dimension")
    for xx in [x0, x0 + w]:
        line(q, (xx, 23), (xx, 34), INK, 0.54, "Extension")
    label(q, 123, 19, "1.20 mm", size=7.15)
    annotate(q, (17, y0), (17, y0 + h), "dimension")
    for yy in [y0, y0 + h]:
        line(q, (14, yy), (26, yy), INK, 0.54, "Extension")
    label(q, 8, 112, "0.96 mm", size=7.1).rotation = 270
    for j in range(12):
        for yy in (42, 182):
            block(q, 39 + j * 14.8, yy - 2.5, 6, 5, c=GREY, fill=GRID)
    for j in range(8):
        for xx in (34, 212):
            block(q, xx - 2.5, 55 + j * 15, 5, 6, c=GREY, fill=GRID)
    block(q, 41, 51, 47, 120)
    label(q, 64, 104, "Input")
    label(q, 64, 115, "buffer")
    block(q, 140, 51, 65, 55, "MDAC", c=BLUE, fill=DATA["annotation"]["active"][1:])
    block(q, 92, 51, 44, 55)
    label(q, 114, 76, "Sub-")
    label(q, 114, 86, "ADC")
    block(q, 92, 110, 113, 34, "Pipeline stages")
    block(q, 92, 148, 113, 23, "Digital correction")
    block(q, 192, 56, 9.5, 9.5, c=ORANGE)
    for yy, ye in [(56, 31), (65.5, 143)]:
        dashed(q, (201.5, yy), (241, ye), ORANGE, 0.75)
    label(q, 123, 204, sub("C", "F") + sub(" = C", "S") + sub(" = 8C", "U"))
    _array(g, 241, SPLIT, "(b)  Adjacent banks")
    _array(g, 379, CENTROID, "(c)  Common centroid")
    label(
        g,
        368,
        207,
        sub("A = C", "F") + sub(" unit      B = C", "S") + [(" unit      D = Dummy", 0)],
    )
    return prs
