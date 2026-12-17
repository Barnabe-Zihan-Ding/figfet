"""Ideal active-high command intervals in a synchronous buck half bridge.

The high-side command falls at t = 0. The low-side command rises four ns
before or after this event. The circuit snapshots show the highlighted
interval, assuming positive inductor current and instantaneous switching.
Only the low-side body diode is shown. The check denotes no overlap of
the two channel commands; no optimal delay or device safety is inferred.
"""

from colors import VECTOR
from symbols import (
    BLUE,
    GREY,
    INK,
    RED,
    annotate,
    arrow,
    canvas,
    cap,
    circle,
    coil,
    dashed,
    dot,
    ground,
    group,
    label,
    line,
    path,
    resistor,
    shade,
    signal_path,
    sub,
    switch,
    verdict,
)

INACTIVE = VECTOR["inactive"]
DELTA_NS = 4


def _bridge(g, x, dead):
    """Snapshot of one commutation, with a common load and filter."""
    # Both FET channels are represented by ideal active-high switches.
    hi, lo, sw = 48, 88, 68
    top, bottom = 29, 107
    leg, diode = x + 69, x + 104
    channel = INACTIVE if dead else RED
    body = BLUE if dead else INACTIVE
    shade(
        g,
        diode - 10 if dead else leg - 20,
        sw - 5 if dead else top + 4,
        29,
        40 if dead else 70,
        good=dead,
    )
    line(g, (leg - 6, top), (leg + 6, top), INK, 1.45, "Supply rail")
    label(g, leg, top - 8, sub("V", "DD"))
    for a, b in [(top, hi - 8), (hi + 8, sw), (sw, lo - 8), (lo + 8, bottom)]:
        line(g, (leg, a), (leg, b), channel)
    for y, side in [(hi, "H"), (lo, "L")]:
        switch(g, leg, y, closed=not dead, vertical=True, c=channel)
        label(
            g,
            x + 26,
            y,
            sub("S", side) + [(" = 0 (OFF)" if dead else " = 1 (ON)", False)],
            GREY if dead else RED,
        )
    ground(g, leg, bottom)
    line(g, (leg, sw), (diode, sw), INK)
    dot(g, leg, sw)
    label(g, x + 85, sw - 8, sub("V", "SW"))
    # D_L is the low-side body diode, anode at ground and cathode at SW.
    d = group(g, "Low-side body diode")
    line(d, (diode, sw), (diode, lo - 5), body)
    path(
        d,
        [(diode - 6, lo + 5), (diode + 6, lo + 5), (diode, lo - 5), (diode - 6, lo + 5)],
        body,
        1.0,
        "Body diode",
    )
    line(d, (diode - 6, lo - 5), (diode + 6, lo - 5), body, 1.3, "Cathode")
    line(d, (diode, lo + 5), (diode, bottom), body)
    ground(d, diode, bottom)
    label(d, diode - 17, lo, sub("D", "L"), BLUE if dead else GREY)
    if dead:
        signal_path(
            g, [(diode + 12, bottom - 6), (diode + 12, sw + 7), (diode + 27, sw + 7)], BLUE
        )
    else:
        signal_path(g, [(leg - 14, top + 8), (leg - 14, bottom - 6)], RED)
        label(g, x + 41, sw, sub("I", "ST"), RED)
    f = group(g, "Output filter and load")
    ind, cout, load = x + 142, x + 177, x + 214
    line(f, (diode, sw), (ind - 16, sw))
    dot(f, diode, sw)
    coil(f, ind, sw)
    line(f, (ind + 16, sw), (x + 234, sw))
    circle(f, x + 234, sw)
    label(f, x + 222, sw - 9, sub("V", "OUT"))
    label(f, ind, sw + 11, "L")
    annotate(f, (ind - 17, sw - 14), (ind + 17, sw - 14), "current")
    label(f, ind, sw - 22, sub("I", "L") + [(" > 0", False)])
    for u, half, title in [(cout, 2.6, sub("C", "OUT")), (load, 13, sub("R", "L"))]:
        dot(f, u, sw)
        line(f, (u, sw), (u, lo - half))
        line(f, (u, lo + half), (u, bottom))
        ground(f, u, bottom)
        label(f, u - 15, lo, title)
    cap(f, cout, lo)
    resistor(f, load, lo)


def _timing(g, x, dead):
    """The same time and logic-level scales are used in both panels."""
    color = BLUE if dead else RED
    t_low = DELTA_NS if dead else -DELTA_NS

    def tx(ns):
        return x + 135 + 8 * ns

    start, end = sorted([tx(0), tx(t_low)])
    shade(g, start, 138, end - start, 58, good=dead, subtle=True)
    for u in (start, end):
        dashed(g, (u, 136), (u, 202), GREY, 0.65)
    arrow(g, (start, 133), (end, 133), color, 0.7, 3.8, True)
    label(
        g,
        (start + end) / 2,
        126,
        sub("t", "DT" if dead else "OV") + [(f" = {DELTA_NS} ns", False)],
        color,
    )
    for key, high, t, falling in [("H", 144, 0, True), ("L", 174, t_low, False)]:
        low = high + 16
        a, b = (high, low) if falling else (low, high)
        label(g, x + 14, high + 8, sub("S", key))
        label(g, x + 30, high, "1", size=7)
        label(g, x + 30, low, "0", size=7)
        path(
            g,
            [(tx(-12), a), (tx(t), a), (tx(t), b), (tx(12), b)],
            INK,
            1.15,
            "Active-high command",
        )
        y = high if not dead else low
        line(g, (start, y), (end, y), color, 1.5, "Selected interval")
    arrow(g, (tx(-12), 200), (tx(12) + 4, 200), INK, 0.73, 3.7)
    for t in [-12, -8, -4, 0, 4, 8, 12]:
        line(g, (tx(t), 200), (tx(t), 203), INK, 0.63, "Time tick")
        label(g, tx(t), 209, str(t).replace("-", "−"), size=7)
    label(g, tx(0), 220, "Time (ns)")


def interlock():
    """Return an editable overlap versus dead-time diagram."""
    prs, g = canvas(242)
    for x, dead in [(0, False), (252, True)]:
        title = "No Overlap" if dead else "Gate Overlap"
        p = group(g, title)
        verdict(p, x + 103 if dead else x + 99, 9, dead)
        label(p, x + 134, 9, title, BLUE if dead else RED, 8.4)
        _bridge(group(p, "Conduction during highlighted interval"), x, dead)
        _timing(group(p, "Ideal gate timing"), x, dead)
        label(
            p,
            x + 126,
            233,
            "(b)  Dead Time and Diode Conduction" if dead else "(a)  Shoot-Through",
            size=8.4,
        )
    return prs
