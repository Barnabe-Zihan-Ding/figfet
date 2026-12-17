"""Static positive-edge D flip-flop, from a CMOS switch to captured data.

The crossed triangles show a bilateral transmission gate. The upper NMOS
control and lower PMOS control (bubble) are complementary. The NMOS bulk
is tied to ground and the PMOS well to VDD. Both source symbols face A.

Each latch has two cascaded inverters, with its feedback TG returning the
second inverter output to the first inverter input. CLK and its complement
are ideal. The master tracks D at low CLK and the slave tracks the master
at high CLK. Delays are illustrative and use a common horizontal scale.
The drawing assumes an initialized low output, no metastability, and no
data changes within the illustrated latch delay of either clock edge.
"""

from check_wiring import audit
from symbols import (
    INK,
    GREY,
    WHITE,
    BLUE,
    ORANGE,
    annotate,
    arrow,
    block,
    canvas,
    circle,
    dashed,
    dot,
    fet,
    finish_deck,
    group,
    label,
    line,
    path,
    route,
    signal_path,
    tg,
    sub,
)

START = 54
HALF = 55
LATCH_DELAY = 6
CLOCK_TO_Q = 12
# Offsets from t=0. The short 182..204 pulse is wholly inside a high clock.
DATA_EDGES = (24, 82, 182, 204, 305, 412)


def _clock_pin(g, x, y, text, inverted, color=INK):
    label(g, x, y, text, color)
    if inverted:
        w = 8.2 if text == "CLK" else 3.1
        line(g, (x - w, y - 4.2), (x + w, y - 4.2), color, 0.68, "Complement")


def _expanded(g):
    q = group(g, "Parallel pass devices / A to B")
    pins = {}
    for pm, name, y, target in [(False, "N", 44, 15), (True, "P", 102, 131)]:
        device = group(q, name + "MOS")
        terminals = fet(
            device, 58, y, pmos=pm, side=1 if pm else -1, horizontal=True, reverse=not pm
        )
        for key, value in terminals.items():
            pins[name + "." + key] = value
        pins["EB" if pm else "E"] = (58, target)
        label(device, 58, y + (-10 if pm else 10), sub("M", name))
        _clock_pin(device, 70, target, "E", pm)
    pins.update(A=(10, 73), B=(106, 73))
    wires = [
        [pins["N.S"], (26, 44), (26, 102), pins["P.S"]],
        [pins["N.D"], (90, 44), (90, 102), pins["P.D"]],
        [pins["A"], (26, 73)],
        [(90, 73), pins["B"]],
        [pins["N.G"], pins["E"]],
        [pins["P.G"], pins["EB"]],
    ]
    dots = [(26, 73), (90, 73)]
    expected = {
        "N.S": "A",
        "P.S": "A",
        "N.D": "B",
        "P.D": "B",
        "N.G": "E",
        "P.G": "EB",
        "A": "A",
        "B": "B",
        "E": "E",
        "EB": "EB",
    }
    errors = audit(dict(pins=pins, wires=wires, dots=dots, expected=expected))
    if errors:
        raise ValueError(errors)
    for pts in wires:
        route(q, pts)
    for xy in dots:
        dot(q, *xy)
    for name in ("A", "B", "E", "EB"):
        circle(q, *pins[name])
    label(q, 10, 63, "A")
    label(q, 106, 63, "B")
    label(q, 58, 149, "E = 1    A ↔ B")
    label(q, 58, 167, "(a)  Transmission gate (TG)", size=8.4, width=114)


def _inverter(g, x, y):
    q = group(g, "CMOS inverter")
    path(q, [(x, y - 11), (x + 19, y), (x, y + 11), (x, y - 11)], INK, 1.22, "Inverter")
    circle(q, x + 21.5, y, 2.5, WHITE, INK, "Output inversion")


def _switch(g, x, y, low, feedback):
    c = ORANGE if low else BLUE
    q = group(
        g,
        ("Feedback" if feedback else "Input")
        + " TG / enabled on CLK "
        + ("low" if low else "high"),
    )
    pins = tg(q, x, y, False, c=c)
    for pin, inverted, dy in [("EN", low, -30), ("EN_BAR", not low, 30)]:
        circle(q, *pins[pin], color=c)
        _clock_pin(q, x, y + dy, "CLK", inverted, c)
    return pins


def _latch(g, master):
    stage = "Master" if master else "Slave"
    x = 139 if master else 322
    q = group(g, stage + " latch")
    block(q, x, 7, 162, 147, c="989898", dash=True)
    label(q, x + 101, 19, stage + " latch", size=8.4)
    front = _switch(q, x + 30, 58, master, False)
    back = _switch(q, x + 103, 110, not master, True)
    _inverter(q, x + 72, 58)
    _inverter(q, x + 111, 58)
    # The feedback switch returns the non-inverted value to X.
    line(q, front["B"], (x + 72, 58))
    line(q, (x + 96, 58), (x + 111, 58))
    route(q, [(x + 59, 58), (x + 59, 110), back["A"]])
    line(q, (x + 135, 58), (x + 149, 58))
    route(q, [(x + 149, 58), (x + 149, 110), back["B"]])
    for u in (59, 149):
        dot(q, x + u, 58)
    track, hold = (ORANGE, BLUE) if master else (BLUE, ORANGE)
    signal_path(q, [(x + 12, 116), (x + 48, 116)], track, width=1.55, head=5.4)
    signal_path(q, [(x + 48, 140), (x + 12, 140)], hold, width=1.55, head=5.4)
    label(q, x + 30, 107, "Track", track)
    label(q, x + 30, 131, "Hold", hold)
    label(q, x + 59, 45, sub("X", "M" if master else "S"))
    label(q, x + 103, 45, sub("Y", "M" if master else "S"))
    # Input and feedback devices belong to opposite clock phases.
    return front["A"], (x + 149, 58)


def _register(g):
    mi, mo = _latch(g, True)
    si, so = _latch(g, False)
    q = group(g, "Data input, master output and slave output")
    line(q, (126, 58), mi)
    circle(q, 126, 58)
    label(q, 126, 48, "D")
    line(q, mo, si)
    label(q, 311, 48, sub("Q", "M"), ORANGE, 8.4)
    line(q, so, (496, 58))
    circle(q, 496, 58)
    label(q, 496, 48, "Q", BLUE, 8.4)
    label(g, 311, 167, "(b)  Positive-edge D flip-flop", size=8.4)


def waveforms():
    """Return transition times and sampled bits for the timing panel."""
    clk = [HALF * k for k in range(1, 8)]
    if any(abs(t - u) <= max(LATCH_DELAY, CLOCK_TO_Q) for t in DATA_EDGES for u in clk):
        raise ValueError("separate the data and clock transitions")
    master = []
    output = []
    samples = []
    d = m = q = 0
    for t in sorted([*clk, *DATA_EDGES]):
        if t in DATA_EDGES:
            d ^= 1
        if t // HALF % 2 == 0 and d != m:
            m = d
            master.append(t + LATCH_DELAY)
        if t in clk[::2]:
            if m != d:
                raise ValueError("master has not acquired the sampled bit")
            samples.append((t, m))
            if q != m:
                q = m
                output.append(t + CLOCK_TO_Q)
    return (clk, DATA_EDGES, master, output), samples


def _trace(g, edges, y, color, title):
    pts = [(START, y)]
    for t in edges:
        pts.append((START + t, pts[-1][1]))
        pts.append((START + t, y - 14 if pts[-1][1] == y else y))
    pts.append((START + 8 * HALF, pts[-1][1]))
    path(g, pts, color, 1.15, title)


def _timing(g):
    traces, samples = waveforms()
    q = group(g, "Complementary latch states")
    for i in range(8):
        x = START + i * HALF
        high = i % 2
        c = BLUE if high else ORANGE
        col = "F2F2FF" if high else "FFF6EC"
        path(
            q,
            [(x, 180), (x + HALF, 180), (x + HALF, 330), (x, 330)],
            col,
            0.01,
            "High clock" if high else "Low clock",
            True,
        )
        label(q, x + HALF / 2, 188, "Hold" if high else "Track", c)
        label(q, x + HALF / 2, 201, "Track" if high else "Hold", c)
    label(q, 27, 188, "Master")
    label(q, 27, 201, "Slave")
    for i in range(9):
        x = START + i * HALF
        dashed(q, (x, 180), (x, 334), GREY if i % 2 else "B7B7B7", 0.56 if i % 2 else 0.44)
    q = group(g, "Clock, input and two stable outputs")
    for edges, y, c, name, txt in zip(
        traces,
        (228, 258, 287, 316),
        (INK, INK, ORANGE, BLUE),
        ("Clock", "Data", "Master output", "Slave output"),
        ("CLK", "D", sub("Q", "M"), "Q"),
    ):
        _trace(q, edges, y, c, name)
        label(q, 27, y - 7, txt, c, 8.4)
    q = group(g, "Bits captured on the rising edges")
    for t, sample in samples:
        x = START + t
        y = 258 - 14 * sample
        arrow(q, (x, 227), (x, 215), INK, 1.07, 4.2)
        circle(q, x, y, 1.7, WHITE, INK, "Sampled bit")
        label(q, x + 8, y - 7, str(sample), size=7)
    q = group(g, "Clock-to-Q interval")
    x = START + HALF
    dashed(q, (x + CLOCK_TO_Q, 317), (x + CLOCK_TO_Q, 330), GREY, 0.5)
    annotate(q, (x, 325), (x + CLOCK_TO_Q, 325), "dimension")
    label(q, x + CLOCK_TO_Q + 13, 325, sub("t", "CQ"))
    arrow(q, (START, 335), (495, 335), INK, 0.75, 4)
    label(q, 493, 343, "t")
    label(q, 252, 347, "(c)  Rising-edge sampling and clock-to-Q delay", size=8.4)


def register():
    """Build the editable transmission gate, master-slave pair and timing."""
    prs, root = canvas(357)
    _expanded(group(root, "(a) CMOS transmission gate"))
    _register(group(root, "(b) Two complementary static latches"))
    _timing(group(root, "(c) Positive-edge capture"))
    return finish_deck(prs)


if __name__ == "__main__":
    register().save("register.pptx")
