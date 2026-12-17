"""Architecture, algorithm and synchronized timing for ideal ADC examples."""

from symbols import (
    INK,
    BLUE,
    RED,
    GRID,
    WHITE,
    group,
    canvas,
    comparator_symbol,
    block,
    switch,
    label,
    sub,
    line,
    route,
    arrow,
    dot,
    dashed,
    cap,
    ground,
    circle,
    path,
)


def sar_trace(fraction, bits=6):
    """Unipolar floor quantizer. Every plotted trial is computed before the decision."""
    if not 0 <= fraction < 1:
        raise ValueError("fraction must be in [0,1)")
    code = 0
    result = []
    for i in reversed(range(bits)):
        trial = code | (1 << i)
        keep = int(fraction * (1 << bits) >= trial)
        if keep:
            code = trial
        result.append((i, trial, keep, code))
    return result


def sar(fraction=0.7125):
    prs, g = canvas(267)
    q = group(g, "Sample and compare")
    label(q, 119, 9, "(a)  6-bit successive approximation", size=8.6)
    circle(q, 15, 41)
    label(q, 16, 31, sub("V", "IN"))
    line(q, (15, 41), (38, 41))
    switch(q, 46, 41)
    label(q, 46, 25, sub("Φ", "S"))
    line(q, (54, 41), (101, 41))
    dot(q, 73, 41)
    line(q, (73, 41), (73, 60.4))
    cap(q, 73, 63)
    line(q, (73, 65.6), (73, 79))
    ground(q, 73, 79)
    label(q, 59, 63, sub("C", "H"))
    label(q, 83, 31, sub("V", "H"))
    comparator_symbol(q, 101, 50)
    line(q, (118, 41), (118, 28))
    label(q, 118, 21, sub("Φ", "C"))
    arrow(q, (135, 50), (157, 50))
    block(q, 157, 33, 45, 34)
    label(q, 179.5, 44, "SAR")
    label(q, 179.5, 55, "logic")
    arrow(q, (202, 50), (235, 50))
    label(q, 220, 40, "D[5:0]", size=7.25)
    q = group(g, "DAC feedback")
    path(q, [(104, 96), (143, 96), (143, 120), (104, 120), (92, 108), (104, 96)], INK, 0.9, "DAC")
    label(q, 120, 108, "6-bit DAC", size=7.3)
    line(q, (120, 120), (120, 130))
    circle(q, 120, 130)
    label(q, 137, 130, sub("V", "REF"))
    route(q, [(179, 67), (179, 108), (147, 108)], BLUE, 1)
    arrow(q, (150, 108), (143, 108), BLUE)
    line(q, (175, 85), (183, 81), BLUE)
    label(q, 190, 83, "6", BLUE)
    label(q, 206, 107, "Trial code", BLUE, size=7.5)
    route(q, [(92, 108), (88, 108), (88, 59), (101, 59)], BLUE, 1)
    label(q, 106, 79, sub("V", "DAC"), BLUE)
    q = group(g, "Decision loop")
    label(q, 119, 146, "(b)  Bit decision, MSB first", size=8.55)
    label(q, 33, 158, "D ← 0,  i ← 5")
    arrow(q, (33, 165), (33, 178))
    block(q, 10, 178, 46, 23)
    label(q, 33, 185, "Set trial", size=7.3)
    label(q, 33, 194, sub("b", "i") + [(" = 1", 0)], size=7.4)
    arrow(q, (56, 189), (68, 189))
    path(q, [(68, 189), (107, 170), (146, 189), (107, 208), (68, 189)], INK, 0.9, "Decision")
    label(q, 107, 189, sub("V", "H") + sub(" ≥ V", "DAC") + [("?", 0)], size=7.4)
    route(q, [(107, 170), (107, 165), (190, 165)])
    arrow(q, (190, 165), (190, 175))
    label(q, 155, 157, "Yes", BLUE, 7.2)
    block(q, 164, 175, 52, 18, sub("Keep b", "i"), BLUE)
    line(q, (146, 189), (146, 211))
    label(q, 155, 202, "No", RED, 7.2)
    route(q, [(146, 211), (146, 216)])
    arrow(q, (146, 216), (164, 216))
    block(q, 164, 207, 52, 18, sub("Clear b", "i"), RED)
    route(q, [(216, 184), (228, 184), (228, 216), (216, 216)])
    dot(q, 228, 216)
    route(q, [(228, 216), (228, 236)])
    arrow(q, (228, 236), (144, 236))
    path(q, [(84, 236), (114, 224), (144, 236), (114, 248), (84, 236)], INK, 0.9, "More bits")
    label(q, 114, 236, "i > 0?", size=7.5)
    line(q, (84, 236), (33, 236))
    arrow(q, (33, 236), (33, 201))
    label(q, 57, 245, "i ← i − 1", size=7.3)
    label(q, 58, 229, "Yes", BLUE, 7.2)
    arrow(q, (114, 248), (114, 254), head=3.3)
    label(q, 135, 251, "No", RED, 7.2)
    label(q, 114, 260, "Done", size=7.4)
    q = group(g, "Synchronized bit trials")
    label(q, 374, 9, "(c)  Trial levels and decisions", size=8.6)
    values = sar_trace(fraction)
    start = 298
    step = 32
    for j in range(7):
        x = start + j * step
        dashed(q, (x, 25), (x, 216), GRID)
    for i, base in enumerate((41, 67)):
        label(q, 261, base - 5, sub("Φ", "S" if i == 0 else "C"), size=7.5)
    route(q, [(276, 29), (294, 29), (294, 41), (490, 41)], INK, 0.94, "Sampling")
    line(q, (276, 67), (298, 67))
    for j, (i, trial, keep, code) in enumerate(values):
        x = start + j * step
        label(q, x + 16, 23, sub("b", str(i)), size=7.5)
        route(
            q,
            [(x, 67), (x + 25, 67), (x + 25, 55), (x + 29, 55), (x + 29, 67), (x + 32, 67)],
            INK,
            0.94,
            "Latch",
        )
    label(q, 357, 83, sub("64 V", "DAC") + sub(" / V", "REF"), BLUE, 7.8)

    def y(v):
        return 177 - 1.32 * v

    for tick in [0, 16, 32, 48, 64]:
        line(q, (start, y(tick)), (490, y(tick)), GRID, 0.46, "Grid")
        label(q, 286, y(tick), str(tick), size=7.2)
    route(q, [(298, y(64)), (298, y(0)), (490, y(0))])
    ref = y(64 * fraction)
    dashed(q, (298, ref), (490, ref), RED, 0.85)
    label(q, 446, 83, sub("V", "H") + sub(" = %.4g V" % fraction, "REF"), RED, 7.55)
    for j, (i, trial, keep, code) in enumerate(values):
        x = start + j * step
        if j:
            line(q, (x, y(values[j - 1][1])), (x, y(trial)), BLUE, 1.1, "Update")
        line(q, (x, y(trial)), (x + step, y(trial)), BLUE, 1.15, "DAC trial")
        circle(q, x + 25, y(trial), 1.6, WHITE, BLUE, "Comparison instant")
        label(q, x + 16, 192, str(trial), BLUE, 7.7)
        label(q, x + 16, 210, str(keep), BLUE if keep else RED, 8.4)
    label(q, 269, 192, "Trial", size=7.45)
    label(q, 269, 210, "Bit", size=7.45)
    line(q, (251, 201), (490, 201), GRID, 0.56)
    code = values[-1][-1]
    label(q, 376, 235, f"D[5:0] = {code:06b}   ({code} / 64 of full scale)", BLUE, 8.3)
    label(q, 376, 252, "Ideal DAC levels at each trial", size=7.35)
    return prs


def pipeline():
    prs, g = canvas(250)
    q = group(g, "Pipeline")
    label(q, 250, 9, "(a)  10-bit pipeline with eight 1.5-bit stages", size=8.6)
    starts = [46, 144, 301, 390]
    for j, x in enumerate(starts):
        c = BLUE if j == 0 else INK
        block(q, x, 27, 57, 33, c=c)
        label(q, x + 28.5, 38, ["Stage 1", "Stage 2", "Stage 8", "Flash"][j], c)
        label(q, x + 28.5, 50, "1.5 bits" if j < 3 else "2 bits", c, size=7.4)
        arrow(q, (x + 28, 60), (x + 28, 87), c)
        line(q, (x + 24, 76), (x + 32, 72), c)
        label(q, x + 37, 74, "2", c, size=7.2)
    label(q, 18, 32, sub("V", "IN"))
    arrow(q, (14, 43), (46, 43))
    circle(q, 14, 43)
    arrow(q, (103, 43), (144, 43))
    label(q, 123, 33, sub("V", "R1"), BLUE)
    arrow(q, (201, 43), (224, 43))
    for x in (239, 250, 261):
        dot(q, x, 43)
        dot(q, x, 74)
    arrow(q, (276, 43), (301, 43))
    arrow(q, (358, 43), (390, 43))
    block(q, 46, 87, 401, 20, "Time alignment and digital error correction")
    arrow(q, (447, 97), (495, 97))
    line(q, (463, 99), (469, 94))
    label(q, 471, 86, "D[9:0]", BLUE)
    q = group(g, "One-stage expansion")
    label(q, 126, 125, "(b)  Residue generation", size=8.6)
    arrow(q, (13, 163), (44, 163))
    label(q, 17, 153, sub("V", "i"))
    block(q, 44, 152, 39, 22, "T/H")
    dot(q, 97, 163)
    arrow(q, (83, 163), (125, 163))
    circle(q, 135, 163, 10, name="Subtract")
    label(q, 135, 163, "Σ", size=9)
    label(q, 117, 155, "+")
    label(q, 146, 180, "−")
    arrow(q, (145, 163), (166, 163), BLUE)
    path(q, [(166, 146), (200, 163), (166, 180), (166, 146)], INK, 0.96, "Residue gain")
    label(q, 178, 163, "2×")
    arrow(q, (200, 163), (237, 163), BLUE)
    label(q, 221, 153, sub("V", "i+1"), BLUE)
    line(q, (97, 163), (97, 206))
    arrow(q, (97, 206), (77, 206))
    block(q, 22, 195, 55, 22, "Sub-ADC", size=7.3)
    line(q, (49, 217), (49, 231))
    dot(q, 49, 231)
    line(q, (49, 231), (135, 231))
    arrow(q, (135, 231), (135, 217))
    label(q, 94, 240, sub("d", "i") + [(" = −1, 0, +1", 0)], size=7.25)
    arrow(q, (49, 231), (14, 231))
    block(q, 110, 195, 50, 22, "Sub-DAC", size=7.35)
    arrow(q, (135, 195), (135, 173))
    label(q, 168, 188, sub("d", "i") + sub("V", "REF") + [(" / 2", 0)])
    q = group(g, "Normalized residue")
    label(q, 378, 125, "(c)  Three-level transfer characteristic", size=8.6)

    def xy(a, b):
        return 382 + a * 105, 184 - b * 38

    for u in [-1, -0.25, 0, 0.25, 1]:
        dashed(q, xy(u, -1), xy(u, 1), GRID if u else INK)
        label(q, xy(u, 0)[0], 230, ("%g" % u).replace("-", "−"), size=6.95)
    for u in [-1, 0, 1]:
        line(q, xy(-1, u), xy(1, u), INK if not u else GRID, 0.58)
        label(q, 266, xy(0, u)[1], str(u).replace("-", "−"), size=7.2)
    for a, b, d in [(-1, -0.25, -1), (-0.25, 0.25, 0), (0.25, 1, 1)]:
        c = BLUE if d == 0 else INK
        line(q, xy(a, 2 * a - d), xy(b, 2 * b - d), c, 1.24, "Residue")
        for value, closed in [(a, True), (b, b == 1)]:
            circle(q, *xy(value, 2 * value - d), 1.45, c if closed else WHITE, c, "Threshold")
    label(q, 377, 242, sub("V", "i") + sub(" / V", "REF"), size=7.6)
    label(q, 304, 137, sub("V", "i+1") + sub(" / V", "REF"), size=7.4)
    return prs
