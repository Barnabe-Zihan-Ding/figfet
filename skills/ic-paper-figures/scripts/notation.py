"""Copyable print calibration sheet. The two-times editing size is intentional."""

from symbols import (
    BLUE,
    GREY,
    INK,
    ORANGE,
    RED,
    ARROWS,
    annotate,
    canvas,
    dashed,
    group,
    label,
    line,
    path,
    shade,
    signal_path,
    sub,
    switch,
    verdict,
)
from colors import DATA


def notation():
    prs, root = canvas(216)
    g = group(root, "Final-size line weights")
    for x, title in [(56, "Function"), (145, "Example"), (219, "Print width")]:
        label(g, x, 10, title, size=8.5)
    line(g, (6, 20), (245, 20), INK, 0.78, "Rule")
    rows = [
        ("Guide", "guide", GREY, 0.55),
        ("Dimension", "dimension", INK, None),
        ("Callout", "leader", INK, None),
        ("Conductor", "wire", INK, 0.75),
        ("Block flow", "flow", INK, None),
        ("Branch current", "current", BLUE, None),
        ("Device stroke", "device", INK, 1.35),
        ("Supply rail", "rail", INK, 1.45),
        ("Larger current", "stronger", BLUE, None),
        ("Signal path", "overlay", RED, 1.78),
    ]
    for i, (name, key, c, w) in enumerate(rows):
        q = group(g, name)
        y = 31 + 18 * i
        width = w or ARROWS[key][0]
        label(q, 56, y, name)
        label(q, 219, y, f"{width:.2f} pt")
        a, b = (107, y), (184, y)
        if key == "guide":
            dashed(q, a, b, c, width)
        elif key == "overlay":
            signal_path(q, [a, b], c)
        elif key in ARROWS:
            annotate(q, a, b, key, c)
        else:
            line(q, a, b, c, width, name)
    line(g, (6, 206), (245, 206), INK, 0.78, "Rule")
    g = group(root, "Reference annotations")
    label(g, 378, 10, "Signal paths and local emphasis", size=8.5)
    line(g, (260, 20), (498, 20), INK, 0.78, "Rule")
    for i, c in enumerate((ORANGE, BLUE)):
        x = 269 + i * 121
        q = group(g, "Path " + str(i + 1))
        label(q, x + 48, 32, ("Charge" if not i else "Feedback"), c)
        signal_path(
            q, [(x, 58), (x, 43), (x + 96, 43), (x + 96, 58)], c, width=1.78 if i else 1.76
        )
        line(q, (x + 8, 60), (x + 88, 60))
        signal_path(q, [(x + 83, 52), (x + 13, 52)], c)
    for i, passed in enumerate((False, True)):
        q = group(g, "State " + str(i + 1))
        x = 268 + i * 121
        y = 93
        col = BLUE if passed else DATA["annotation"]["disabled"][1:]
        shade(q, x + 30, 75, 38, 27, good=passed)
        line(q, (x + 7, y), (x + 41, y), col)
        switch(q, x + 49, y, passed, c=col)
        line(q, (x + 57, y), (x + 91, y), col)
        verdict(q, x + 22, 114, passed)
        label(q, x + 60, 114, "Path closed" if passed else "Path open", BLUE if passed else RED)
    line(g, (260, 128), (498, 128), INK, 0.65, "Rule")
    label(g, 378, 139, "Timing windows and thresholds", size=8.5)
    q = group(g, "Highlighted pulse timing")
    for good, x, name in [(False, 310, "1"), (True, 390, "2")]:
        shade(q, x, 165, 80, 35, good=good, subtle=True)
        label(q, x + 40, 156, sub("Φ", name))
        dashed(q, (x, 163), (x, 201))
    dashed(q, (470, 163), (470, 201))
    label(q, 285, 182, sub("V", "OUT"))
    dashed(q, (310, 182), (470, 182), GREY)
    path(q, [(310, 194), (390, 194), (390, 170), (470, 170)], BLUE, 1.15, "Output")
    line(g, (260, 206), (498, 206), INK, 0.78, "Rule")
    return prs
