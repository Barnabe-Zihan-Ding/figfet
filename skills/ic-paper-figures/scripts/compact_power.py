"""Recompose switching periods and the full SRAM transaction at one-column width.

All dimensions refer to a 252 pt print width on the usual 2x working deck.
Panel extraction can keep the complete top-level group in each returned deck.
"""

from pptx.enum.dml import MSO_LINE_DASH_STYLE

from interleaved import COLORS, GREEN, STATES
from sram import PRE, SE, WE, WL, _pre, trajectory
from symbols import (
    BLUE,
    GREY,
    INK,
    ORANGE,
    RED,
    WHITE,
    annotate,
    arrow,
    canvas,
    circle,
    dashed,
    finish_deck,
    group,
    label,
    line,
    path,
    sub,
)


def _ticks(g, xs, y, labels, tip=12):
    """Common period axis for commands and the corresponding inductor currents."""
    arrow(g, (xs[0], y), (xs[-1] + tip, y), INK, 0.75, 4)
    label(g, xs[-1] + tip + 6, y, "t")
    for x, value in zip(xs, labels):
        line(g, (x, y), (x, y + 3), INK, 0.67, "Tick")
        if value:
            label(g, x, y + 10, value, size=7.1)


def interleaved_timing():
    """Same three periods and current directions as the matched two-phase example."""
    prs, root = canvas(193, width=252)
    top = group(root, "(c) Interleaved operation at half duty")
    bands = group(top, "Alternating phases")
    xs = [34 + 31 * n for n in range(7)]
    a, b = xs[0], xs[-1]
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        k = i % 2
        path(
            bands,
            [(x0, 4), (x1, 4), (x1, 125), (x0, 125)],
            ("FFF6ED", "F3F3FF")[k],
            0.01,
            "Phase " + STATES[k],
            True,
        )
        label(bands, (x0 + x1) / 2, 12, sub("Φ", STATES[k]), COLORS[k], 8.4)
    for x in xs:
        dashed(bands, (x, 4), (x, 131), "ABABAB", 0.46)
    sw = group(top, "Switch-node voltages")
    i_l = group(top, "Balanced inductor currents")
    dashed(i_l, (a, 82), (b, 82), GREY, 0.5)
    label(i_l, 17, 82, sub("I", "O") + [(" / 2", 0)])
    for k, c in enumerate(COLORS):
        y = 23 + 23 * k
        wave = []
        for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
            v = y if i % 2 == k else y + 13
            wave.extend([(x0, v), (x1, v)])
        path(sw, wave, c, 1.12, "Switch voltage " + str(k + 1))
        label(sw, 17, y + 6.5, sub("v", "SW" + str(k + 1)), c)
        label(sw, 235, y, sub("V", "IN"))
        label(sw, 235, y + 13, "0", size=7.1)
        currents = [(x, 97 if i % 2 == k else 67) for i, x in enumerate(xs)]
        path(i_l, currents, c, 1.27, "Inductor current " + str(k + 1))
        label(i_l, 17, currents[0][1], sub("i", "L" + str(k + 1)), c, 8.4)
    for y in (67, 97):
        line(i_l, (b + 2, y), (b + 12, y), GREY, 0.5, "Ripple limit")
    annotate(i_l, (b + 7, 67), (b + 7, 97), "dimension")
    label(i_l, 240, 82, sub("Δi", "L"))
    q = group(top, "Summed current and period")
    line(q, (a, 115), (b, 115), GREEN, 1.35, "Sum current")
    label(q, 17, 115, sub("i", "L1") + sub(" + i", "L2"))
    label(q, 235, 115, sub("I", "O"), GREEN, 8.4)
    _ticks(
        q,
        xs,
        131,
        [
            "0",
            sub("T", "S") + [(" / 2", 0)],
            sub("T", "S"),
            None,
            sub("2T", "S"),
            None,
            sub("3T", "S"),
        ],
    )
    label(q, 69, 156, "Ideal CCM     D = 0.5")
    label(q, 181, 156, "Phase shift = 180°")
    label(q, 69, 169, sub("L", "1") + sub(" = L", "2") + [(" = L", 0)])
    label(q, 181, 169, sub("Δ(i", "L1") + sub(" + i", "L2") + [(") = 0", 0)], GREEN)
    label(q, 126, 184, "(c)  Interleaved operation at half duty", size=8.4)
    return finish_deck(prs)


def buck_timing():
    """Three analytical CCM periods with D = 3/8 and both slope intervals."""
    prs, root = canvas(132, width=252)
    top = group(root, "(c) Ideal continuous conduction at D = 3/8")
    sw = group(top, "High and low intervals")
    currents = group(top, "Inductor ripple and mean")
    xs = [37 + 61 * n for n in range(4)]
    dashed(currents, (xs[0], 79), (xs[-1], 79), GREY, 0.48)
    for a, b in zip(xs, xs[1:]):
        middle = a + (b - a) * 3 / 8
        for x in (a, middle):
            dashed(sw, (x, 21), (x, 96), "ADADAD", 0.48)
        path(
            sw,
            [(a, 48), (a, 30), (middle, 30), (middle, 48), (b, 48)],
            INK,
            1.03,
            "Switch voltage",
        )
        line(currents, (a, 93), (middle, 65), ORANGE, 1.22, "Rising current")
        line(currents, (middle, 65), (b, 93), BLUE, 1.22, "Falling current")
        if a == xs[0]:
            for x0, x1, title, color in [(a, middle, "D", ORANGE), (middle, b, "(1 − D)", BLUE)]:
                annotate(sw, (x0 + 1, 19), (x1 - 1, 19), "dimension", color)
                label(sw, (x0 + x1) / 2, 10, sub(title + "T", "S"), color)
    dashed(sw, (xs[-1], 21), (xs[-1], 96), "ADADAD", 0.48)
    label(sw, 14, 39, sub("V", "SW"))
    label(sw, 26, 30, sub("V", "IN"))
    label(sw, 26, 48, "0", size=7.1)
    label(currents, 14, 70, sub("I", "L"))
    label(currents, 26, 79, sub("I", "O"))
    for y in [65, 93]:
        line(currents, (222, y), (232, y), GREY, 0.48, "Ripple limit")
    annotate(currents, (227, 65), (227, 93), "dimension")
    label(currents, 240, 79, sub("ΔI", "L"))
    _ticks(currents, xs, 98, ["0", sub("T", "S"), sub("2T", "S"), sub("3T", "S")])
    label(currents, 126, 123, "(c)  Ideal continuous conduction at D = 3/8", size=8.4)
    return finish_deck(prs)


def sram_timing():
    """Preserve the 600 ps trajectory, control edges and all three readouts."""
    prs, root = canvas(209, width=252)
    top = group(root, "(c) Read and write waveforms")
    phases = group(top, "Cycle boundaries")

    def x(t):
        return 34 + t / 3

    for a, b, title, c, band in [
        (0, 120, "Precharge", INK, "F6F6F6"),
        (120, 250, "Read 0", BLUE, "F2F2FF"),
        (250, 360, "Restore", INK, "F6F6F6"),
        (360, 550, "Write 1", RED, "FEF2F2"),
        (550, 600, "Hold", INK, "F6F6F6"),
    ]:
        path(
            phases,
            [(x(a), 4), (x(b), 4), (x(b), 167), (x(a), 167)],
            band,
            0.01,
            "Phase band",
            True,
        )
        label(phases, x((a + b) / 2), 12, title, c, size=7.1, width=(x(b) - x(a)) + 1)
    for t in [0, 120, 250, 360, 550, 600]:
        dashed(phases, (x(t), 4), (x(t), 167), "ADADAD", 0.48)
    controls = group(top, "Active-low precharge, word line and enables")
    for y, on, quiet_high, tag, c in [
        (32, PRE, True, "PRE", INK),
        (50, WL, False, "WL", INK),
        (68, SE, False, "SE", BLUE),
        (86, WE, False, "WE", RED),
    ]:
        if tag == "PRE":
            _pre(controls, 16, y - 5)
        else:
            label(controls, 16, y - 5, tag, c)
        quiet = y - 10 * quiet_high
        active = y - 10 * (not quiet_high)
        pts = [(x(0), quiet)]
        for a, b in on:
            if a == 0:
                pts = [(x(0), active)]
            else:
                pts.extend([(x(a), quiet), (x(a), active)])
            pts.extend([(x(b), active), (x(b), quiet)])
        path(controls, pts + [(x(600), quiet)], c, 1.04, tag)
    data = trajectory()
    traces = group(top, "Bit lines and storage nodes")
    for y, k in [(126, 3), (162, 1)]:
        label(traces, 243, y - 30, "1 V", size=7.1)
        label(traces, 243, y, "0 V", size=7.1)
        for i, c in enumerate((BLUE, RED)):
            text = (("BL", "BLB") if k == 3 else ("Q", "QB"))[i]
            yy = y - 22 + 12 * i
            label(traces, 11, yy, text, c, size=7.1)
            legend = line(traces, (21, yy), (30, yy), c, 1.08, "Trace key")
            wave = path(traces, [(x(row[0]), y - 30 * row[k + i]) for row in data], c, 1.08, text)
            if i:
                for item in (legend, wave):
                    item.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    marks = group(top, "Sense margin, read disturbance and write crossing")
    mark = SE[0][0]
    _, _, _, bl, blb = data[mark]
    v = 126 - 30 * bl
    dashed(marks, (x(mark), 68), (x(mark), v), BLUE, 0.52)
    circle(marks, x(mark), v, 1.35, WHITE, BLUE, "Sense instant")
    label(marks, x(185), 112, "BLB − BL", BLUE, size=7.1)
    label(marks, x(185), 121, f"{1000 * (blb - bl):.0f} mV", BLUE)
    t, q, *_ = max(data[120:250], key=lambda row: row[1])
    v = 162 - 30 * q
    circle(marks, x(t), v, 1.3, WHITE, BLUE, "Read disturb")
    label(marks, x(190), 143, f"{1000 * q:.0f} mV", BLUE)
    annotate(marks, (x(185), 148), (x(t) + 1, v - 1.5), "leader", BLUE)
    for a, b in zip(data, data[1:]):
        if a[1] <= a[2] and b[1] > b[2]:
            f = (a[2] - a[1]) / (b[1] - b[2] + a[2] - a[1])
            t = a[0] + f
            v = 162 - 30 * (a[1] + f * (b[1] - a[1]))
            circle(marks, x(t), v, 1.4, WHITE, INK, "Q = QB")
            annotate(marks, (x(464), v), (x(t) + 2.4, v), "leader")
            label(marks, x(502), v - 3, "Flip")
            label(marks, x(502), v + 4, f"{t:.0f} ps", size=7.1)
    for t in range(0, 601, 100):
        line(marks, (x(t), 167), (x(t), 170), INK, 0.66, "Tick")
        label(marks, x(t), 176, str(t), size=7.1)
    line(marks, (x(0), 167), (x(600), 167), INK, 0.75, "Time axis")
    label(marks, 134, 187, "Time (ps)")
    label(marks, 126, 200, "(c)  Read and write waveforms", size=8.4)
    return finish_deck(prs)
