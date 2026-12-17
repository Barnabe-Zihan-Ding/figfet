"""Two-phase current-mode buck. Build one continuous implementation drawing.

The two matched DCR filters recover the series resistance drop. Each comparator
resets its own PWM latch when the compensated sense voltage exceeds V_C.
The clocks are interleaved. Driver triangles include the required level shifts.
This is an original functional design example, independent of simulation data.
"""

from pathlib import Path
import argparse

from panels import _leaves, _regroup
from symbols import (
    BLUE,
    INK,
    ORANGE,
    WHITE,
    amp,
    arrow,
    block,
    canvas,
    power_cap,
    circle,
    coil,
    comparator_symbol,
    dot,
    diode,
    logic_driver,
    fet,
    finish_deck,
    ground,
    group,
    label,
    line,
    path,
    resistor,
    route,
    source,
    sub,
)


def control(parent, n, y):
    """Set at a phase edge. Reset on positive crossing of the control voltage."""
    g = group(parent, "Peak-current modulator " + n)
    circle(g, 43, y - 18, 7, WHITE, INK, "Sum")
    for dx, dy in ((0, 3.5), (3.5, 0)):
        line(g, (43 - dx, y - 18 - dy), (43 + dx, y - 18 + dy), INK, 1)
    cmp = comparator_symbol(g, 64, y - 9)
    line(g, (50, y - 18), cmp["+"])
    line(g, (7, y), cmp["-"])
    if n == "2":
        dot(g, 7, y)
    label(g, 20, y - 7, sub("V", "C"))
    # Each slope generator is reset by its own clock.
    block(g, 10, y - 50, 21, 16)
    path(
        g,
        [(13, y - 38), (20, y - 46), (20, y - 38), (27, y - 46), (27, y - 38)],
        ORANGE,
        1.0,
        "Ramp",
    )
    route(g, [(20, y - 34), (20, y - 18), (36, y - 18)])
    line(g, (20, y - 50), (20, y - 58))
    circle(g, 20, y - 58)
    label(g, 20, y - 66, sub("Φ", n))
    # Same time origin as the set pulse below. Rising current starts at set.
    edge = 60 if n == "1" else 82
    times = sorted(
        {
            48,
            101,
            *(
                x
                for t in (edge - 44, edge, edge + 44)
                for x in (t, t + 18)
                if 48 < x < 101
            ),
        }
    )

    def sensed(t):
        dt = (t - edge) % 44
        return y - 35 - 10 * (dt / 18 if dt <= 18 else (44 - dt) / 26)

    path(g, [(t, sensed(t)) for t in times], BLUE, 1.0, "DCR voltage cue")
    # Native latch and nonoverlap outputs remain individually selectable.
    block(g, 109, y - 18, 26, 36)
    line(g, cmp["out"], (109, y - 9))
    for dx, dy, pin in [(6, -9, "R"), (6, 9, "S"), (20, 0, "Q")]:
        label(g, 109 + dx, y + dy, pin)
    line(g, (135, y), (146, y))
    block(g, 146, y - 13, 35, 26)
    label(g, 163.5, y - 4.5, "Non-")
    label(g, 163.5, y + 4.5, "overlap")
    line(g, (90, y + 9), (109, y + 9))
    circle(g, 90, y + 9)
    label(g, 79, y + 9, sub("Φ", n))
    # Local edge cues carry no numerical scale.
    t = edge
    path(
        g,
        [
            (48, y + 29),
            (t, y + 29),
            (t, y + 21),
            (t + 6, y + 21),
            (t + 6, y + 29),
            (101, y + 29),
        ],
        INK,
        0.92,
        "Clock cue",
    )
    label(g, 34, y + 25, "0°" if n == "1" else "180°")


def bridge(parent, n, y):
    g = group(parent, "Bootstrap and synchronous bridge " + n)
    drivers = {}
    for high, k, name in [(True, -1, "H"), (False, 1, "L")]:
        z = y + k * 22
        driver = group(g, "Driver " + name + n)
        drv = drivers[name] = logic_driver(driver, 205, z)
        route(driver, [(181, y + k * 8), (191, y + k * 8), (191, z), drv["in"]])

        pins = fet(driver, 253, z)
        line(driver, drv["out"], pins["G"])
        label(driver, 265, z, sub("M", name + n))
        label(driver, 230, z + k * 7, sub("D", name + n))
        line(driver, pins["S" if high else "D"], (253, y))
    line(g, (253, y - 30), (253, y - 46))
    line(g, (246, y - 46), (260, y - 46), INK, 1.45, "Supply rail")
    label(g, 253, y - 53, sub("V", "IN"))
    # The top driver floats between BST and SW. The low driver uses V_DRV.
    db = diode(g, 158, y - 46, horizontal=True)
    route(g, [db["K"], (212, y - 46), drivers["H"]["V+"]])
    line(g, (131, y - 46), db["A"])

    circle(g, 131, y - 46)
    label(g, 115, y - 46, sub("V", "DRV"))
    label(g, 158, y - 57.5, sub("D", "B" + n))
    label(g, 211, y - 53, sub("V", "BS" + n))
    dot(g, 185, y - 46)
    # Place the bootstrap capacitor outside the PWM control block.
    line(g, (185, y - 46), (185, y - 34.6))
    power_cap(g, 185, y - 32)
    route(g, [(185, y - 29.4), (185, y), (253, y)])
    label(g, 170, y - 32, sub("C", "B" + n))
    line(g, drivers["H"]["V-"], (212, y))
    dot(g, 212, y)
    dot(g, 253, y)
    line(g, drivers["L"]["V+"], (212, y + 9))
    circle(g, 212, y + 9)
    label(g, 228, y + 9, sub("V", "DRV"))
    route(g, [drivers["L"]["V-"], (212, y + 37), (253, y + 37), (253, y + 30)])
    dot(g, 253, y + 37)
    line(g, (253, y + 37), (253, y + 43))
    ground(g, 253, y + 43)
    label(g, 235, y - 7, sub("V", "SW" + n))


def sense(parent, n, y):
    g = group(parent, "Inductor and DCR sensing " + n)
    line(g, (253, y), (286, y))
    coil(g, 302, y)
    line(g, (318, y), (333, y))
    resistor(g, 346, y, False)
    line(g, (359, y), (382, y))
    label(g, 302, y - 11, sub("L", n))
    label(g, 346, y + 12, sub("r", "L" + n))
    arrow(g, (285, y + 12), (310, y + 12), w=1.05, head=4.6)
    label(g, 321, y + 12, sub("i", "L" + n))
    # The capacitor voltage is sensed with high impedance, positive on the left.
    dot(g, 279, y)
    route(g, [(279, y), (279, y - 30), (291, y - 30)], BLUE)
    resistor(g, 304, y - 30, False)
    line(g, (317, y - 30), (340.4, y - 30), BLUE)
    power_cap(g, 343, y - 30, False, BLUE)
    line(g, (345.6, y - 30), (382, y - 30), BLUE)
    label(g, 304, y - 40, sub("R", "S" + n), BLUE)
    label(g, 343, y - 19, sub("C", "S" + n), BLUE)
    # Use the same node as the phase output, after the winding resistance.
    line(g, (382, y - 30), (382, y))
    # Reuse the same amplifier as the error stage. Lower input senses the
    # RC node, upper input senses the output. Neither lead crosses the other.
    pins = amp(g, 316, y - 66, side=-1, plus_top=False, title=sub("A", "S"))
    for x, terminal in [(332, "+"), (354, "-")]:
        pin = pins[terminal]
        route(g, [(x, y - 30), (x, pin[1]), pin], BLUE)
        dot(g, x, y - 30, BLUE)
    route(g, [pins["out"], (43, y - 66), (43, y - 25)], BLUE, 0.9)
    arrow(g, (105, y - 66), (92, y - 66), BLUE)
    label(g, 78, y - 74, sub("V", "S" + n), BLUE)


def clock(parent):
    g = group(parent, "Interleaved clock generator")
    block(g, 405, 26, 45, 34)
    label(g, 427.5, 38, "Phase")
    label(g, 427.5, 48, "generator")
    line(g, (385, 43), (405, 43))
    circle(g, 385, 43)
    label(g, 390, 35, "CLK")
    for y, n in [(34, "1"), (52, "2")]:
        line(g, (450, y), (471, y))
        circle(g, 471, y)
        label(g, 483, y, sub("Φ", n))


def feedback(parent):
    g = group(parent, "Common output and load")
    line(g, (382, 88), (382, 185))
    line(g, (382, 88), (491, 88))
    for x in [382, 404, 443, 479]:
        dot(g, x, 88)
    dot(g, 382, 185)
    circle(g, 491, 88)
    label(g, 484, 79, sub("V", "O"))
    power_cap(g, 404, 109)
    source(g, 443, 109)
    line(g, (404, 88), (404, 106.4))
    line(g, (443, 88), (443, 99))
    route(g, [(404, 111.6), (404, 125), (443, 125), (443, 119)])
    dot(g, 443, 125)
    line(g, (443, 125), (443, 133))
    ground(g, 443, 133)
    label(g, 416, 109, sub("C", "O"))
    label(g, 459, 109, sub("I", "O"))
    g = group(parent, "Outer voltage loop and Type II compensation")
    resistor(g, 479, 122)
    line(g, (479, 88), (479, 109))
    line(g, (479, 135), (479, 173))
    label(g, 491, 122, sub("R", "1"))
    resistor(g, 479, 186)
    label(g, 491, 186, sub("R", "2"))
    ground(g, 479, 199)
    pins = amp(g, 449, 167, -1, False, "OTA")
    dot(g, 479, 158)
    line(g, (479, 158), pins["-"])
    label(g, 465, 150, sub("V", "FB"))
    line(g, (462, 176), pins["+"])
    circle(g, 462, 176)
    label(g, 461, 187, sub("V", "REF"))
    route(g, [pins["out"], (400, 167), (400, 268), (7, 268), (7, 88)])
    line(g, (400, 213), (446, 213))
    dot(g, 400, 213)
    dot(g, 413, 213)
    resistor(g, 413, 230)
    line(g, (413, 213), (413, 217))
    line(g, (413, 243), (413, 245.4))
    power_cap(g, 413, 248)
    line(g, (413, 250.6), (413, 261))
    ground(g, 413, 261)
    power_cap(g, 446, 236)
    line(g, (446, 213), (446, 233.4))
    line(g, (446, 238.6), (446, 261))
    ground(g, 446, 261)
    label(g, 425, 230, sub("R", "Z"))
    label(g, 425, 248, sub("C", "Z"))
    label(g, 459, 236, sub("C", "P"))
    label(g, 387, 259, sub("V", "C"))
    arrow(g, (287, 268), (275, 268))


def build():
    deck, slide = canvas(275)
    for n, y in (("1", 88), ("2", 215)):
        phase = group(slide, "Phase " + n)
        control(phase, n, y)
        bridge(phase, n, y)
        sense(phase, n, y)
    clock(slide)
    feedback(slide)
    # Save the library's editing primitives at their actual two-column size.
    deck.slide_width //= 2
    deck.slide_height //= 2
    for obj in _leaves(slide):
        for dim in ("left", "top", "width", "height"):
            setattr(obj, dim, round(getattr(obj, dim) / 2))
        for query, attr in ((".//a:rPr[@sz]", "sz"), ("./p:spPr/a:ln[@w]", "w")):
            for el in obj._element.xpath(query):
                el.set(attr, str(round(int(el.get(attr)) / 2)))
    _regroup(slide)
    return finish_deck(deck)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--render", action="store_true")
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    target = args.out / "current_mode.pptx"
    build().save(target)
    if args.render:
        from render import render
        from print_audit import audit

        render(args.out, [target.stem], width_px=2400, proof_px=1150, check=True)
        proof = audit(target, 177.8, pdf=target.with_suffix(".pdf"))
        if proof["errors"] or proof["warnings"]:
            raise ValueError(proof)
