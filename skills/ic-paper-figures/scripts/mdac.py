"""Single-ended equivalent of a 1.5-bit flip-around multiplying DAC.

All voltages are relative to common mode. Assume ideal switches, equal
capacitors, zero OTA input current and a settled virtual ground. The sub-ADC
samples Vi at the end of ΦS. Its decision drives one reference during ΦA.
"""

from symbols import (
    BLUE,
    GRID,
    INK,
    ORANGE,
    amp,
    comparator_symbol,
    arrow,
    block,
    canvas,
    cap,
    circle,
    dot,
    ground,
    group,
    label,
    line,
    route,
    sub,
    switch,
)


def mdac_transfer(vin, vref=1.0):
    """Return the two comparator bits, signed digit and ideal residue."""
    if not vref > 0 or not -vref <= vin <= vref:
        raise ValueError("Use positive VREF and |Vi| <= VREF")
    high = int(vin >= vref / 4)
    low = int(vin >= -vref / 4)
    digit = high + low - 1
    return high, low, digit, 2 * vin - digit * vref


def _phase(parent, offset, acquiring):
    """Use invariant anchors so a phase change only moves switch blades."""
    x = offset
    g = group(parent, "Sampling" if acquiring else "Residue amplification")
    sample = ORANGE if acquiring else INK
    hold = INK if acquiring else BLUE
    heading = "(a)  Sampling in " if acquiring else "(b)  Residue amplification in "
    label(g, x + 126, 8, [(heading, False)] + sub("Φ", "S" if acquiring else "A"), size=8.5)

    # The same input drives the outside plates of both capacitors in ΦS.
    line(g, (x + 14, 75), (x + 32, 75), sample)
    circle(g, x + 14, 75)
    dot(g, x + 32, 75, sample)
    label(g, x + 15, 65, sub("V", "i"))
    line(g, (x + 32, 47), (x + 32, 103), sample)
    for y, name in [(47, "F"), (103, "S")]:
        line(g, (x + 32, y), (x + 46, y), sample)
        switch(g, x + 54, y, acquiring, c=sample)
        label(g, x + 54, y - 15, sub("Φ", "S"), sample)
        line(g, (x + 62, y), (x + 79, y), sample)
        line(g, (x + 79, y), (x + 99.4, y))
        cap(g, x + 102, y, False)
        line(g, (x + 104.6, y), (x + 122, y))
        dot(g, x + 79, y)
        label(g, x + 102, y - 13, sub("C", name))

    line(g, (x + 122, 47), (x + 122, 103))
    line(g, (x + 122, 75), (x + 153, 75))
    dot(g, x + 122, 75)
    label(g, x + 109, 72, sub("V", "X"))
    amp(g, x + 153, 84, plus_top=False, title="A")
    route(g, [(x + 153, 93), (x + 141, 93), (x + 141, 104)])
    ground(g, x + 141, 104)
    line(g, (x + 187, 84), (x + 237, 84))
    circle(g, x + 237, 84)
    label(g, x + 233, 74, sub("V", "i+1"))
    line(g, (x + 220, 84), (x + 220, 108.4))
    cap(g, x + 220, 111)
    line(g, (x + 220, 113.6), (x + 220, 126))
    ground(g, x + 220, 126)
    dot(g, x + 220, 84)
    label(g, x + 206, 111, sub("C", "L"))

    # Unity feedback resets the OTA. The reset opens before CF becomes feedback.
    route(g, [(x + 135, 75), (x + 135, 50), (x + 162, 50)], sample)
    dot(g, x + 135, 75, sample)
    switch(g, x + 170, 50, acquiring, c=sample)
    label(g, x + 170, 36, sub("Φ", "S"), sample)
    line(g, (x + 178, 50), (x + 202, 50), sample)
    line(g, (x + 202, 50), (x + 202, 84), sample if acquiring else hold)
    dot(g, x + 202, 84)
    route(g, [(x + 79, 47), (x + 79, 25), (x + 121, 25)], hold)
    switch(g, x + 129, 25, not acquiring, c=hold)
    label(g, x + 129, 36, sub("Φ", "A"), hold)
    route(g, [(x + 137, 25), (x + 202, 25), (x + 202, 50)], hold)
    dot(g, x + 202, 50)
    route(g, [(x + 79, 103), (x + 79, 129), (x + 62, 129)], hold)
    switch(g, x + 54, 129, not acquiring, c=hold)
    label(g, x + 54, 141, sub("Φ", "A"), hold)
    line(g, (x + 46, 129), (x + 14, 129), hold)
    circle(g, x + 14, 129)
    label(g, x + 18, 119, sub("V", "DAC"))
    if acquiring:
        eq = sub("Q", "X") + sub(" = −(C", "F") + sub(" + C", "S") + sub(")V", "i")
    else:
        eq = (
            sub("Q", "X")
            + sub(" = −C", "F")
            + sub("V", "i+1")
            + sub(" − C", "S")
            + sub("V", "DAC")
        )
    label(g, x + 139, 126, eq, sample if acquiring else hold)


def _comparators(parent):
    g = group(parent, "Latched sub-ADC and ternary code")
    label(g, 124, 171, "(c)  Sub-ADC decision at the sampling edge", size=8.5)
    line(g, (13, 222), (31, 222))
    circle(g, 13, 222)
    dot(g, 31, 222)
    label(g, 14, 212, sub("V", "i"))
    line(g, (31, 189), (31, 239))
    for y, name, sign in [(198, "H", "+"), (248, "L", "−")]:
        line(g, (31, y - 9), (89, y - 9))
        comparator_symbol(g, 89, y)
        line(g, (74, y + 9), (89, y + 9))
        circle(g, 74, y + 9)
        label(g, 52, y + 9, sub(sign + "V", "REF") + [(" / 4", False)])
        arrow(g, (123, y), (161, y))
        label(g, 142, y - 9, sub("b", name))
    block(g, 161, 187, 52, 72)
    label(g, 187, 210, "Latch")
    label(g, 187, 223, "and")
    label(g, 187, 236, "decode")
    arrow(g, (213, 223), (245, 223), BLUE)
    label(g, 230, 212, sub("d", "i"), BLUE)
    label(g, 131, 279, sub("d", "i") + sub(" = b", "H") + sub(" + b", "L") + [(" − 1", False)])


def _selection(parent):
    g = group(parent, "Three-level reference selection")
    label(g, 380, 171, sub("(d)  Reference selection for d", "i") + [(" = 0", False)], size=8.5)
    for x, b in [(273, "H"), (296, "L")]:
        label(g, x, 188, sub("b", b))
    label(g, 323, 188, sub("d", "i"), BLUE)
    line(g, (260, 196), (337, 196))
    line(g, (339, 185), (339, 269), GRID, 0.56)
    line(g, (454, 207), (454, 259))
    for j, (bh, bl, code, sign) in enumerate(
        [("1", "1", "+1", "+"), ("0", "1", "0", ""), ("0", "0", "−1", "−")]
    ):
        y = 207 + 26 * j
        label(g, 273, y, bh)
        label(g, 296, y, bl)
        label(g, 323, y, code, BLUE)
        if sign:
            label(g, 361, y, sub(sign + "V", "REF"))
        else:
            label(g, 361, y, "0")
        active = code == "0"
        trace = BLUE if active else INK
        line(g, (378, y), (404, y), trace)
        line(g, (420, y), (454, y), trace)
        circle(g, 378, y, color=trace)
        switch(g, 412, y, active, c=trace)
        label(g, 412, y - 15, sub("d", "i") + [(" = " + code, False)], trace)
    dot(g, 454, 233, BLUE)
    line(g, (454, 233), (490, 233), BLUE)
    circle(g, 490, 233, color=BLUE)
    label(g, 478, 223, sub("V", "DAC"), BLUE)
    label(g, 394, 279, sub("V", "DAC") + sub(" = d", "i") + sub("V", "REF"), BLUE)


def mdac():
    """Generate two phase views and the matching decision and DAC circuits."""
    prs, g = canvas(290)
    _phase(g, 0, True)
    _phase(g, 252, False)
    _comparators(g)
    _selection(g)
    q = group(g, "Charge conservation")
    label(q, 123, 152, "Single-ended equivalent")
    label(q, 252, 152, sub("C", "F") + sub(" = C", "S"))
    label(
        q,
        382,
        152,
        sub("V", "i+1") + sub(" = 2V", "i") + sub(" − d", "i") + sub("V", "REF"),
        BLUE,
        size=8.4,
    )
    return prs
