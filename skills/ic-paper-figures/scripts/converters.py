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


def pipeline_trace(vin):
    """Return eight normalized MDAC rows, 2-bit flash and corrected 10-bit word.

    The bipolar input is normalized to VREF. Each signed decision d_i
    becomes the two-bit subcode u_i = d_i + 1. Alignment delays all
    subcodes for sample k to the same edge before their weighted sum.
    The output uses offset binary and saturates at the upper endpoint.
    """
    from mdac import mdac_transfer

    rows = []
    x = vin
    for i in range(1, 9):
        _, _, digit, residue = mdac_transfer(x)
        u = digit + 1
        rows.append((x, digit, residue, u, u << (9 - i)))
        x = residue
    flash = min(3, int(2 * (1 + x)))
    return rows, flash, flash + sum(row[-1] for row in rows)


def _chain(root):
    q = group(root, "(a) Residue chain and subcode alignment")
    label(q, 252, 8, "(a)  10-bit pipeline with eight 1.5-bit stages and a 2-bit flash", size=8.5)
    circle(q, 8, 39)
    arrow(q, (8, 39), (36, 39))
    label(q, 18, 29, sub("V", "1"))
    for i in range(9):
        c = BLUE if i == 0 else INK
        x = 36 + i * 50
        cell = group(q, "Stage " + str(i + 1) if i < 8 else "Final flash")
        block(cell, x, 24, 32, 30, c=c)
        label(cell, x + 16, 33, sub("S", str(i + 1)) if i < 8 else "Flash", c)
        label(cell, x + 16, 45, "1.5 b" if i < 8 else "2 b", c)
        if i < 8:
            arrow(cell, (x + 32, 39), (x + 50, 39), c)
            label(cell, x + 41, 30, sub("V", str(i + 2)), c)
        arrow(cell, (x + 16, 54), (x + 16, 75), c)
        line(cell, (x + 12, 66), (x + 20, 62), c)
        label(cell, x + 27, 64, sub("u", str(i + 1)) if i < 8 else "F", c)
    block(q, 36, 75, 432, 16, "Time alignment and digital error correction")
    arrow(q, (468, 83), (498, 83), BLUE)
    label(q, 485, 74, "D[9:0]", BLUE)
    line(q, (478, 86), (485, 80), BLUE)


def _stage(root):
    q = group(root, "(b) One-stage residue calculation")
    label(q, 126, 106, "(b)  Residue generation in stage i", size=8.4)
    arrow(q, (6, 137), (22, 137))
    label(q, 13, 128, sub("V", "i"))
    block(q, 22, 127, 30, 20, "T/H")
    arrow(q, (52, 137), (121, 137))
    dot(q, 64, 137)
    circle(q, 131, 137, 10, name="Subtractor")
    label(q, 131, 137, "Σ", size=8.2)
    label(q, 113, 130, "+")
    label(q, 141, 152, "−")
    arrow(q, (141, 137), (166, 137), BLUE)
    path(q, [(166, 120), (200, 137), (166, 154), (166, 120)], INK, 1.12, "Residue gain")
    label(q, 178, 137, "2×")
    arrow(q, (200, 137), (240, 137), BLUE)
    label(q, 220, 128, sub("V", "i+1"), BLUE)
    arrow(q, (64, 137), (64, 166))
    block(q, 42, 166, 44, 22, "Sub-ADC")
    arrow(q, (8, 177), (42, 177))
    label(q, 23, 168, sub("±V", "REF") + [(" / 4", 0)])
    arrow(q, (86, 177), (109, 177))
    label(q, 97, 168, sub("u", "i"))
    dot(q, 97, 177)
    arrow(q, (97, 177), (97, 196))
    block(q, 109, 166, 44, 22, "Sub-DAC")
    arrow(q, (131, 166), (131, 147))
    label(q, 176, 162, sub("d", "i") + sub("V", "REF") + [(" / 2", 0)])
    label(q, 97, 204, sub("u", "i") + sub(" = d", "i") + [(" + 1", 0)])
    label(q, 193, 196, sub("x", "i") + sub(" = V", "i") + sub(" / V", "REF"))
    label(q, 193, 210, sub("x", "i+1") + sub(" = 2x", "i") + sub(" − d", "i"), BLUE)


def _transfer(root, first):
    from symbols import ORANGE

    q = group(root, "(c) Normalized residue transfer")
    label(q, 378, 106, "(c)  Normalized residue transfer", size=8.4)

    def xy(a, b):
        return 387 + 104 * a, 162 - 40 * b

    for u in [-1, -0.25, 0, 0.25, 1]:
        dashed(q, xy(u, -1), xy(u, 1), GRID if u else INK)
        label(q, xy(u, 0)[0], 211, ("%g" % u).replace("-", "−"), size=7.1)
    for u in [-1, -0.5, 0, 0.5, 1]:
        line(q, xy(-1, u), xy(1, u), INK if not u else GRID, 0.55)
        label(q, 271, xy(0, u)[1], f"{u:g}".replace("-", "−"), size=7.1)
    for a, b, d in [(-1, -0.25, -1), (-0.25, 0.25, 0), (0.25, 1, 1)]:
        c = BLUE if d == first[1] else INK
        line(q, xy(a, 2 * a - d), xy(b, 2 * b - d), c, 1.24, "Residue")
        for value, closed in [(a, True), (b, b == 1)]:
            circle(q, *xy(value, 2 * value - d), 1.55, c if closed else WHITE, c, "Threshold")
    label(q, 253, 162, sub("x", "i+1")).rotation = 270
    label(q, 387, 222, sub("x", "i"))
    mark = xy(first[0], first[2])
    circle(q, *mark, 2.3, ORANGE, INK, "First stage operating point")
    arrow(q, (452, 182), (mark[0] + 2, mark[1] + 1), INK, 0.62, 3.4)
    label(q, 459, 192, f"{first[0]:+.2f} → {first[2]:+.2f}".replace("-", "−"), BLUE)
    label(q, 316, 131, sub("d", "i") + [(" = −1", 0)])
    label(q, 400, 131, sub("d", "i") + [(" = 0", 0)])
    label(q, 471, 152, sub("d", "i") + [(" = +1", 0)], BLUE)


def _timing(root, rows, flash, code):
    """Track one sample. Each residue advances at the next phase boundary.

    Odd stages sample in phase 1 and amplify in phase 2. Even stages do
    the opposite. Flash resolves in the half-cycle following stage eight.
    Assume a filled pipeline, ideal clock complements and no output register.
    """
    from symbols import ORANGE, GREY, rgb

    q = group(root, "(d) Half-cycle pipeline timing and weighted sum")
    label(q, 252, 236, "(d)  Sample k through the pipeline and digital correction", size=8.4)
    # The center of a highlighted cell carries the value at its right edge.
    start = 44
    pitch = 32
    step = 11.5
    for j in range(5):
        u = start + pitch * (2 * j + 1)
        label(q, u, 249, f"Cycle {j + 1}")
        line(q, (u - pitch + 2, 256), (u + pitch - 2, 256), INK, 0.64)
    for j in range(10):
        u = start + j * pitch
        label(q, u + 16, 264, sub("Φ", str(1 + j % 2)))
        line(q, (u, 259), (u, 385), GRID, 0.42)
    line(q, (364, 259), (364, 385), GRID, 0.42)
    label(q, 21, 264, "Signal")
    for j in range(10):
        y = 276 + j * step
        row = group(q, "Residue " + str(j) if j < 9 else "Flash decision")
        if j == 0:
            node = sub("Input  x", "1")
        elif j == 9:
            node = "Flash  F"
        else:
            node = sub("S", str(j)) + sub(" → x", str(j + 1))
        label(row, 20, y, node)
        for n in range(j % 2, 10, 2):
            shift = (n - j) // 2
            if abs(shift) > 1:
                continue
            mid = start + n * pitch + pitch / 2
            active = shift == 0
            fill = "EAF0FF" if active else "F4F5F6"
            c = BLUE if active else GRID
            path(
                row,
                [
                    (mid - 16, y),
                    (mid - 13, y - 5),
                    (mid + 13, y - 5),
                    (mid + 16, y),
                    (mid + 13, y + 5),
                    (mid - 13, y + 5),
                ],
                c,
                0.65,
                "Valid cell",
                True,
            ).fill.fore_color.rgb = rgb(fill)
            if active:
                value = (
                    f"{rows[j][0] if j < 8 else rows[-1][2]:+.2f}".replace("-", "−")
                    if j < 9
                    else f"{flash:02b}"
                )
                label(row, mid, y, value, ORANGE if j == 1 else BLUE, size=7.1)
            else:
                label(row, mid, y, "k − 1" if shift < 0 else "k + 1", GREY, size=7.1)
    label(q, 435, 249, "Aligned sample k", BLUE)
    line(q, (375, 256), (496, 256), INK, 0.64)
    for x, ttl in [
        (386, sub("d", "i")),
        (419, sub("u", "i") + [("[1:0]", 0)]),
        (467, "Contribution"),
    ]:
        label(q, x, 270, ttl)
    line(q, (375, 281), (496, 281), GRID, 0.55)
    for i, (_, d, _, u, term) in enumerate(rows):
        y = 276 + (i + 1) * step
        label(q, 386, y, ("−1", "0", "+1")[d + 1], size=7.1)
        label(q, 419, y, f"{u:02b}", size=7.1)
        label(q, 467, y, f"{u} × {2 ** (8 - i)} = {term}", size=7.1)
    label(q, 386, 379.5, "F")
    label(q, 419, 379.5, f"{flash:02b}", size=7.1)
    label(q, 467, 379.5, str(flash), size=7.1)
    line(q, (375, 386), (496, 386), INK, 0.64)
    label(q, 435, 395, f"D[k] = {code:010b}  ({code})", BLUE)
    label(q, 195, 395, "One sample per cycle       Stage delay = 0.5 cycle", size=7.4)


def pipeline():
    """A two-phase 10-bit pipeline, resolved at x1 = +0.41."""
    prs, root = canvas(403)
    rows, flash, code = pipeline_trace(0.41)
    _chain(root)
    _stage(root)
    _transfer(root, rows[0])
    _timing(root, rows, flash, code)
    return prs
