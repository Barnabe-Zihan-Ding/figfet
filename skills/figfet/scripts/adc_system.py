"""Six-bit differential SAR using common-mode based switching.

Voltages in mV. The two 32C arrays track the input on the top plates
with every bottom plate at midrail. Each bit except the last moves
one matched capacitor pair from midrail to opposite rails. A unit
dummy on each side remains at midrail. Comparator rising edges sample
the settled levels. Falling edges commit decisions and launch updates.
"""

from math import exp
from symbols import (
    BLUE,
    ORANGE,
    INK,
    WHITE,
    GRID,
    GREY,
    canvas,
    group,
    label,
    sub,
    route,
    path,
    switch,
    circle,
    line,
    cap,
    dot,
    comparator_symbol,
    arrow,
    dashed,
    block,
    finish_deck,
)


def conversion(vin=364):
    """Return (bit, P voltage, N voltage, latch output), MSB first."""
    ref = 1024
    common = ref / 2
    if not -ref <= vin < ref:
        raise ValueError("Differential input must be within [−1024, 1024) mV")
    p, n = common + vin / 2, common - vin / 2
    steps = []
    for bit in reversed(range(6)):
        keep = int(p >= n)
        steps.append((bit, p, n, keep))
        if bit:
            weight = 2 ** (bit - 1)
            delta = (1 - 2 * keep) * common * weight / 32
            p, n = p + delta, n - delta
    assert sum(b << i for i, p, n, b in steps) == int((vin + ref) // 32)
    return steps


def _bank(root, steps, side):
    name, ink = ("P", BLUE) if side == -1 else ("N", ORANGE)
    g = group(root, name + " sampling switch and capacitor array")

    def y(h):
        return 87 + side * h

    line(g, (8, y(9)), (24, y(9)))
    circle(g, 8, y(9))
    label(g, 14, y(20), sub("V", "IN+" if side < 0 else "IN−"))
    switch(g, 32, y(9))
    label(g, 33, y(26), sub("Φ", "S"))
    line(g, (40, y(9)), (236, y(9)), ink, 1.05)
    label(g, 227, y(18), sub("V", name), ink, 8.3)
    block(g, 45, min(y(81), y(47)), 154, 34)
    for k, (bit, p, n, decision) in enumerate(steps):
        x = 58 + 32 * k
        weight = 2 ** max(0, bit - 1)
        h = group(g, f"{name} / " + (f"bit {bit}" if bit else "unit dummy"))
        dot(h, x, y(9), ink)
        line(h, (x, y(9)), (x, y(28) - side * 2.6))
        cap(h, x, y(28))
        label(h, x + (16 if weight >= 10 else 14 if weight > 1 else 11), y(28), (str(weight) if weight > 1 else "") + "C")
        if not bit:
            line(h, (x, y(28) + side * 2.6), (x, y(44)))
            circle(h, x, y(44))
            label(h, x, y(53), sub("V", "CM"))
            continue
        line(h, (x, y(28) + side * 2.6), (x, y(54)))
        chosen = side * (2 * decision - 1)
        line(h, (x, y(54)), (x + 8 * chosen, y(66)), ink, 1.12, "Selected reference")
        circle(h, x, y(54), 1.53, WHITE, INK, "Contact")
        for contact in (-1, 0, 1):
            c = ink if contact == chosen else INK
            circle(h, x + 8 * contact, y(66), 1.53, c if c == ink else WHITE, c, "Contact")
        label(h, x, y(75), sub("b", str(bit)))
    route(g, [(304, y(23)), (304, y(64)), (216, y(64))], INK, 0.94)
    arrow(g, (216, y(64)), (199, y(64)), w=0.94)
    line(g, (251, y(64) + 2.7), (257, y(64) - 2.7), INK, 0.9)
    label(g, 254, y(74), "B[5:1]")


def _core(root, steps):
    g = group(root, "Top-plate sampling and complementary switching")
    for side in [-1, 1]:
        _bank(g, steps, side)
    h = group(g, "Clocked comparator and SAR register")
    comparator_symbol(h, 236, 87)
    line(h, (253, 78), (253, 57))
    circle(h, 253, 57)
    label(h, 253, 47, sub("Φ", "C"))
    arrow(h, (270, 87), (281, 87))
    block(h, 281, 64, 46, 46)
    label(h, 304, 81, "6-bit SAR", size=8.3)
    label(h, 304, 94, "logic", size=8.3)
    arrow(h, (327, 87), (361, 87), w=1)
    label(h, 345, 77, "D[5:0]")
    line(h, (341, 90), (347, 84))
    # Rising edge compares, falling edge commits and selects the next tap.
    arrow(h, (353, 103), (327, 103))
    circle(h, 353, 103)
    label(h, 345, 113, sub("Φ", "C"))
    label(h, 265, 120, "32C per side")
    label(h, 265, 133, sub("V", "REF") + [(" = 1.024 V", 0)])
    label(h, 122, 87, "B[5:1] = " + "".join(str(t[3]) for t in steps[:-1]))


def _switching(root):
    g = group(root, "First bit update and selection rule")
    line(g, (369, 6), (369, 168), GRID, 0.65)
    label(g, 435, 10, sub("First update  (b", "5") + [(" = 1)", 0)], size=8.3)
    for tag, voltage, y in [("H", sub("V", "REF"), 28), ("M", sub("V", "CM"), 50), ("L", "0", 72)]:
        label(g, 386, y, voltage)
        label(g, 407, y, tag)
        dashed(g, (415, y), (494, y), GRID)
    line(g, (415, 50), (445, 50), INK, 1.2)
    for dy, ink, name in [(22, BLUE, "P"), (-22, ORANGE, "N")]:
        path(g, [(445, 50), (452, 50 + dy), (494, 50 + dy)], ink, 1.45, name + " bottom plate")
        label(g, 474, 50 + dy * 0.56, "16C (" + name + ")", ink)
    dot(g, 445, 50)
    label(g, 435, 87, "Contact order   L – M – H", size=8.3)
    for x, text, ink in [(398, "State", INK), (446, "P", BLUE), (481, "N", ORANGE)]:
        label(g, x, 104, text, ink)
    line(g, (378, 112), (496, 112), INK, 0.72)
    for y, state, p, n in [
        (122, "Initial", "M", "M"),
        (140, sub("b", "i") + [(" = 1", 0)], "L", "H"),
        (158, sub("b", "i") + [(" = 0", 0)], "H", "L"),
    ]:
        label(g, 398, y, state)
        label(g, 446, y, p, BLUE)
        label(g, 481, y, n, ORANGE)


def _curve(values, start, end):
    """A finite edge for readability only. Comparison levels are exact."""
    points = [(start, values[start])]
    for k in range(start + 1, end):
        points.append((k, values[k - 1]))
        for i in range(1, 15):
            u = i / 14
            s = (1 - exp(-5 * u)) / (1 - exp(-5))
            points.append((k + 0.42 * u, values[k - 1] + s * (values[k] - values[k - 1])))
    return points + [(end, values[end - 1])]


def _timing(root, steps):
    g = group(root, "Sample, compare and update")

    def x(k):
        return 91 + k * 45

    def y(v):
        return 263 - (v - 512) * 0.174

    line(g, (7, 178), (497, 178), GRID, 0.64)
    for j in range(-1, 7):
        dashed(g, (x(j), 195), (x(j), 324), GRID)
    for j, text in [(-1, "Sample")] + [(k, sub("b", str(t[0]))) for k, t in enumerate(steps)]:
        label(g, x(j + 0.5), 187, text)
    label(g, 23, 201, sub("Φ", "S"))
    label(g, 23, 217, sub("Φ", "C"))
    path(g, [(x(-1), 196), (x(-0.07), 196), (x(-0.07), 206), (x(6), 206)], INK, 1.02, "Sample")
    clk = [(x(-1), 222)]
    for j in range(6):
        clk += [(x(j + 0.72), 222), (x(j + 0.72), 212), (x(j + 1), 212), (x(j + 1), 222)]
    path(g, clk, INK, 1.02, "Compare on rising edge")
    for v in [320, 512, 704]:
        line(g, (x(-1), y(v)), (x(6), y(v)), GREY if v == 512 else GRID, 0.5)
        label(g, 29, y(v), str(v), size=7.1)
    label(g, 17, 245, "(mV)", size=7.1)
    line(g, (x(-1), y(704)), (x(-1), y(320)))
    for k, ink, name in [(1, BLUE, "P"), (2, ORANGE, "N")]:
        values = [t[k] for t in steps]
        pts = [(-1, values[0])] + _curve(values, 0, 6)
        path(g, [(x(t), y(v)) for t, v in pts], ink, 1.44, "Comparator input " + name)
        label(g, x(-0.5), y(values[0]) + (9 if k == 1 else -9), sub("V", name), ink, 8.3)
        for j, v in enumerate(values[:3]):
            circle(g, x(j + 0.72), y(v), 1.65, WHITE, ink, "Decision")
    label(g, 24, 309, sub("ΔV", "PN"))
    label(g, 24, 323, "Bit")
    for j, (bit, p, n, dec) in enumerate(steps):
        label(g, x(j + 0.5), 309, f"{p - n:+.0f}".replace("-", "−"))
        label(g, x(j + 0.5), 323, str(dec), BLUE if dec else ORANGE, 8.3)
    line(g, (6, 316), (361, 316), GRID, 0.6)
    label(g, x(-0.5), 309, "(mV)", size=7.1)
    h = group(root, "Final three decisions at increased vertical scale")
    left = x(3.42)
    for a, b in [
        ((left, 257), (361, 257)),
        ((361, 257), (361, 269)),
        ((361, 269), (left, 269)),
        ((left, 269), (left, 257)),
    ]:
        dashed(h, a, b, INK, 0.62)
    for a, b in [((361, 257), (395, 222)), ((361, 269), (395, 298))]:
        line(h, a, b, GREY, 0.6)
    label(h, 435, 188, "Final three decisions", size=8.3)

    def X(t):
        return 399 + (t - 3.42) * 37

    def Y(v):
        return 260 - (v - 512) * 1.18

    for v in [480, 512, 544]:
        line(h, (X(3.42), Y(v)), (X(6), Y(v)), GREY if v == 512 else GRID, 0.52)
        label(h, 386, Y(v) - 5 if v == 544 else (Y(v) + 5 if v == 480 else Y(v)), str(v), size=7.1)
    for j in [3, 4, 5]:
        label(h, X(j + 0.72), 207, sub("b", str(5 - j)))
        dashed(h, (X(j + 0.72), 214), (X(j + 0.72), 297), GRID)
    for k, ink, name in [(1, BLUE, "P"), (2, ORANGE, "N")]:
        values = [t[k] for t in steps]
        pts = [(3.42, values[3])] + _curve(values, 3, 6)[1:]
        path(h, [(X(t), Y(v)) for t, v in pts], ink, 1.42, name + " input zoom")
        for j in (3, 4, 5):
            circle(h, X(j + 0.72), Y(values[j]), 1.7, WHITE, ink, "Decision")
    code = "".join(str(t[3]) for t in steps)
    label(h, 437, 316, "D[5:0] = " + code, size=8.3)


def adc_system():
    prs, root = canvas(333)
    steps = conversion()
    _core(root, steps)
    _switching(root)
    _timing(root, steps)
    return prs


if __name__ == "__main__":
    finish_deck(adc_system()).save("adc_system.pptx")
