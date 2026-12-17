"""Purpose-built one-column layouts for wide, multi-part FigFET panels."""

from symbols import (
    INK,
    BLUE,
    ORANGE,
    GRID,
    WHITE,
    canvas,
    group,
    arrow,
    block,
    circle,
    label,
    sub,
    line,
    path,
    shade,
    dashed,
    unit,
)


def chain():
    deck, root = canvas(248, 252)
    q = group(root, "Folded eight-stage pipeline")
    label(q, 126, 10, "(a)  10-bit pipeline ADC", size=8.5)
    for row in range(2):
        y = 46 + row * 79
        for j in range(4):
            stage = 1 + j + 4 * row
            x = 32 + 49 * j
            c = BLUE if stage == 1 else INK
            arrow(q, (x - 19, y), (x, y))
            label(q, x - 10, y - 9, sub("V", str(stage)))
            block(q, x, y - 13, 30, 26, c=c)
            label(q, x + 15, y - 5, sub("S", str(stage)), c)
            label(q, x + 15, y + 5, "1.5 b", c)
            arrow(q, (x + 15, y + 13), (x + 15, y + 31), c)
            label(q, x + 25, y + 21, sub("u", str(stage)), c)
        arrow(q, (209, y), (234, y))
        label(q, 222, y - 10, sub("V", "5" if row == 0 else "9"))
        block(q, 32, y + 31, 177, 17, "Align subcodes " + ("1–4" if not row else "5–8"))
        if row == 0:
            line(q, (209, 85), (246, 85))
            line(q, (246, 85), (246, 165))
            arrow(q, (246, 165), (209, 165))
    arrow(q, (13, 203), (39, 203))
    label(q, 23, 193, sub("V", "9"))
    block(q, 39, 190, 46, 26, "2 b flash")
    arrow(q, (85, 203), (114, 203))
    label(q, 99, 194, "F")
    block(q, 114, 190, 75, 26, "Correction")
    arrow(q, (151, 173), (151, 190))
    label(q, 185, 181, "Aligned bits")
    arrow(q, (189, 203), (232, 203), BLUE)
    label(q, 214, 194, "D[9:0]", BLUE)
    label(q, 126, 232, "Stages 1–4 and 5–8 share the same sample index.")
    return deck


def pipeline_steps():
    from converters import pipeline_trace

    rows, f, code = pipeline_trace(0.41)
    deck, root = canvas(267, 252)
    q = group(root, "Half cycles and correction")
    label(q, 126, 10, "(d)  Residue propagation for sample k", size=8.4)
    for x, h in [
        (28, "Cycle"),
        (64, "Phase"),
        (104, "Signal"),
        (150, "Value"),
        (192, "Code"),
        (229, "Weight"),
    ]:
        label(q, x, 31, h)
    line(q, (8, 42), (244, 42))
    for i in range(10):
        y = 52 + i * 17
        if i % 2 == 1:
            shade(q, 8, y - 7.5, 236, 15, True, True)
        for x, t in [
            (28, str(i // 2 + 1)),
            (64, sub("Φ", str(1 + i % 2))),
            (104, sub("x", str(i + 1)) if i < 9 else "Flash"),
        ]:
            label(q, x, y, t)
        v = rows[i][0] if i < 8 else rows[-1][2]
        label(
            q,
            150,
            y,
            f"{v:+.2f}".replace("-", "−") if i < 9 else str(f),
            ORANGE if i == 1 else BLUE,
        )
        if i:
            label(q, 192, y, f"{rows[i - 1][3] if i <= 8 else f:02b}")
            label(q, 229, y, str(2 ** (9 - i) if i < 9 else 1))
    line(q, (8, 216), (244, 216))
    label(q, 126, 229, "One sample per cycle     Stage delay = 0.5 cycle")
    label(q, 126, 247, f"D[k] = {code:010b}  ({code})", BLUE, size=8.4)
    return deck


def register_pair():
    from register import _latch

    deck, root = canvas(365, 252)
    for master in (True, False):
        row = group(root, "Master row" if master else "Slave row")
        _latch(row, master)
        dx, dy = (-94, 0) if master else (-277, 170)

        def move(items):
            for obj in items:
                if hasattr(obj, "shapes"):
                    move(obj.shapes)
                    obj._element.recalculate_extents()
                else:
                    obj.left += unit(dx)
                    obj.top += unit(dy)

        move(row)
        y = 58 + dy
        line(row, (18, y), (57.4, y))
        line(row, (194, y), (234, y))
        circle(row, 18, y)
        circle(row, 234, y)
        label(row, 19, y - 11, "D" if master else sub("Q", "M"))
        label(row, 232, y - 11, sub("Q", "M") if master else "Q")
    label(row, 126, 341, "(b)  Positive-edge D flip-flop", size=8.5)
    return deck


def register_timing():
    from register import waveforms, HALF, CLOCK_TO_Q

    deck, root = canvas(200, 255)
    q = group(root, "Latch states and samples")
    label(q, 127, 9, "(c)  Rising-edge capture", size=8.4)
    traces, samples = waveforms()

    def x(t):
        return 45 + t * 25 / HALF

    for j in range(8):
        left = x(j * HALF)
        shade(q, left, 23, 25, 140, j % 2 == 1, True)
        for y, track in [(32, j % 2 == 0), (45, j % 2 == 1)]:
            label(
                q,
                left + 12.5,
                y,
                "Track" if track else "Hold",
                ORANGE if j % 2 == 0 else BLUE,
                size=7.1,
            )
        dashed(q, (left, 23), (left, 163), GRID, 0.42)
    label(q, 23, 32, "Master")
    label(q, 23, 45, "Slave")
    for changes, y, c, name in zip(
        traces, (76, 103, 130, 157), (INK, INK, ORANGE, BLUE), ("CLK", "D", sub("Q", "M"), "Q")
    ):
        label(q, 24, y - 7, name, c)
        pts = [(45, y)]
        for t in changes:
            pts.extend([(x(t), pts[-1][1]), (x(t), y - 14 if pts[-1][1] == y else y)])
        path(q, pts + [(245, pts[-1][1])], c, 1.05, "Transition")
    for t, d in samples:
        arrow(q, (x(t), 75), (x(t), 63), INK, 1, 3.8)
        circle(q, x(t), 103 - 14 * d, 1.5, WHITE, INK, "Sample")
        label(q, x(t) + 5, 96 - 14 * d, str(d))
    for t in (HALF, HALF + CLOCK_TO_Q):
        dashed(q, (x(t), 157), (x(t), 178), INK, 0.48)
    label(q, 95, 171, sub("t", "CQ"))
    arrow(q, (85, 171), (x(HALF + CLOCK_TO_Q), 171), INK, 0.64, 3)
    arrow(q, (57, 171), (x(HALF), 171), INK, 0.64, 3)
    arrow(q, (45, 184), (245, 184))
    label(q, 245, 192, "t")
    return deck


def shares_panel():
    from budget import BUDGET, FILLS, shares
    from plot_grid import draw_grid, reserve

    d, g = canvas(166, 252)
    q = group(g, "Power and area")
    label(q, 126, 10, "(c)  Power and area shares", size=8.4)
    a, b = (shares([r[i] for r in BUDGET]) for i in [1, 2])
    draw_grid(q, (62, 42, 206, 156), [68 + 33 * i for i in range(5)], [])
    path(q, [(62, 42), (206, 42), (206, 156), (62, 156), (62, 42)], INK, 0.96, "Frame")
    reserve(q, 134, 53, 106, 14, legend=True)
    for i in range(5):
        x = 68 + 33 * i
        label(q, x, 33, str(10 * i) + "%")
    label(q, 228, 25, "Power − area", size=7.1)
    label(q, 228, 35, "(pp)", size=7.1)
    for i, (v, w) in enumerate(zip(a, b)):
        y = 70 + 19 * i
        label(q, 32, y, BUDGET[i][0])
        x1, x2 = 68 + 330 * v, 68 + 330 * w
        c = FILLS[i]
        if abs(x2 - x1) < 6:
            y1, y2 = y - 3, y + 3
        else:
            y1 = y2 = y
        line(q, (x1, y1), (x2, y2), c, 1.5)
        circle(q, x1, y1, 2.5, c, INK, "Power")
        circle(q, x2, y2, 2.5, WHITE, INK, "Area")
        label(q, 228, y, f"{100 * (v - w):+.1f}".replace("-", "−"))
    for x, t, c, offset in [(89, "Power", INK, 19), (130, "Active area", WHITE, 28)]:
        circle(q, x, 53, 2.5, c, INK, "Legend")
        label(q, x + offset, 53, t)
    return d


def build_compact(key, letter):
    """Only call for stock examples. Never replace supplied drawings with presets."""
    if (key, letter) == ("ldo_nodes", "a"):
        from ldo_nodes import ldo_nodes

        return ldo_nodes(single=True)
    if key == "pll":
        from compact_pll import pll_loop, pll_timing

        return (pll_loop if letter == "a" else pll_timing)()
    if key == "class_ab" and letter == "a":
        from class_ab import compact_stage

        return compact_stage()
    if key == "hybrid" and letter == "a":
        from compact_hybrid import hybrid_stage

        return hybrid_stage()
    if letter == "c" and key in {"sram", "buck", "interleaved"}:
        from compact_power import sram_timing, buck_timing, interleaved_timing

        return {"sram": sram_timing, "buck": buck_timing, "interleaved": interleaved_timing}[key]()
    factory = {
        ("register", "b"): register_pair,
        ("register", "c"): register_timing,
        ("budget", "c"): shares_panel,
        ("pipeline", "a"): chain,
        ("pipeline", "d"): pipeline_steps,
    }.get((key, letter))
    return factory() if factory else None
