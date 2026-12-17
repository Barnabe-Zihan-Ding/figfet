"""Turn-off of an NMOS sampling a locally constant input.

Assume a stiff input, high-impedance readout, fixed overlap capacitance and
a grounded p body. Use effective signed channel charge Qch <= 0 and its
partition alpha towards the hold node. Delta Vg,off is only the gate swing
seen by the floating node. The portion absorbed by the input while the
switch still conducts is excluded. Electron arrows show particle motion.

The three small output traces share a vertical scale. Their idealized edge
indicates superposition, without implying time separation or measured data.
"""

import math

from node_wave import pulse
from section_view import _region, _sup
from symbols import (
    BLUE,
    ORANGE,
    INK,
    WHITE,
    annotate,
    block,
    canvas,
    cap,
    circle,
    dot,
    fet,
    ground,
    group,
    label,
    line,
    route,
    sub,
    switch,
)


GATE_HIGH = 1.2
GATE_AT_ISOLATION = 0.7


def turn_off(qch, alpha, ch, cov, dvg):
    """Return signed injection, feedthrough and total voltage steps (C, F, V)."""
    if not all(math.isfinite(v) for v in (qch, alpha, ch, cov, dvg)):
        raise ValueError("Use finite charge, partition, capacitances and gate swing")
    if ch <= 0 or cov < 0 or not 0 <= alpha <= 1:
        raise ValueError("Use CH > 0, Cov >= 0 and a fraction in [0, 1]")
    if qch > 0 or dvg > 0:
        raise ValueError("NMOS turn-off requires nonpositive Qch and gate swing")
    ci = alpha * qch / (ch + cov)
    ft = cov * dvg / (ch + cov)
    return ci, ft, ci + ft


def _step(q, x, width, step, full_scale, color, tag):
    """The same time origin and relative scale for every hold-node trace."""
    pulse(
        q,
        x,
        17,
        width,
        21,
        [(0, 0), (1, 0), (1, step), (2, step)],
        color,
        tag,
        guides=(1,),
        baseline=0,
        limits=(full_scale, 0),
    )
    end = 17 + 21 * step / full_scale
    if end - 17 >= 9:
        annotate(q, (x + width - 6, 17.5), (x + width - 6, end - 0.5), "dimension", color)
    label(q, x + width + 10, (17 + end) / 2, sub("ΔV", tag), color)


def _storage(q, x, y, top, bottom):
    line(q, (x, top), (x, y - 2.6))
    cap(q, x, y)
    line(q, (x, y + 2.6), (x, bottom))
    ground(q, x, bottom)
    dot(q, x, top)
    label(q, x - 14, y, sub("C", "H"))


def _sampler(parent, total):
    q = group(parent, "NMOS sampler and total voltage step")
    pulse(
        q,
        28,
        17,
        58,
        21,
        [(0, GATE_HIGH), (1, GATE_HIGH), (1, 0), (2, 0)],
        INK,
        "Gate voltage",
        guides=(1,),
    )
    label(q, 41, 8, "Track", size=7.1)
    label(q, 74, 8, "Hold", size=7.1)
    _step(q, 105, 53, total, total, INK, "H")
    label(q, 127, 8, sub("V", "H"))
    fet(q, 57, 83, horizontal=True, reverse=True)
    label(q, 57, 94, sub("M", "S"))
    line(q, (13, 83), (49, 83))
    circle(q, 13, 83)
    label(q, 17, 73, sub("V", "IN"))
    line(q, (57, 46), (57, 68))
    circle(q, 57, 46)
    label(q, 45, 47, sub("V", "G"))
    line(q, (65, 83), (166, 83))
    circle(q, 166, 83)
    label(q, 166, 73, sub("V", "H"))
    # Only the gate-to-hold overlap contributes to this high-impedance node.
    line(q, (57, 60), (85.4, 60))
    cap(q, 88, 60, vertical=False, c=BLUE)
    route(q, [(90.6, 60), (119, 60), (119, 83)])
    dot(q, 57, 60)
    dot(q, 119, 83)
    label(q, 88, 47, sub("C", "OV"), BLUE)
    _storage(q, 143, 101, 83, 117)
    annotate(q, (48, 103), (29, 103), "signal", ORANGE)
    annotate(q, (66, 103), (85, 103), "signal", ORANGE)
    label(q, 57, 115, "Channel electrons", ORANGE)
    label(q, 89, 133, sub("C", "Σ") + sub(" = C", "H") + sub(" + C", "OV"))
    label(q, 89, 146, sub("ΔV", "H") + sub(" = ΔV", "CI") + sub(" + ΔV", "FT") + [(" < 0", False)])
    label(q, 89, 162, "(a)  NMOS turn-off", size=8.5)


def _partition(parent, ci, total):
    q = group(parent, "Charge partition at turn-off")
    _step(q, 228, 56, ci, total, ORANGE, "CI")
    # The channel borders the two diffusions. Negative carrier markers
    # and the arrows describe electrons moving out towards both contacts.
    silicon = group(q, "Channel of the sampling transistor")
    route(silicon, [(189, 69), (189, 118), (331, 118), (331, 69)], w=1.008)
    line(silicon, (186, 69), (334, 69), INK, 1.008, "Surface")
    for x, tag in [(211, "IN"), (309, "H")]:
        _region(silicon, x - 16, x + 16, 69, 90, 4, "Diffusion")
        _sup(silicon, x, 80, "n", "+")
        block(silicon, x - 9, 66, 18, 3)
        line(silicon, (x, 50), (x, 66))
        circle(silicon, x, 50)
        label(silicon, x, 40, sub("V", tag))
    block(silicon, 222, 59, 76, 7)
    line(silicon, (260, 48), (260, 59))
    circle(silicon, 260, 48)
    label(silicon, 247, 48, sub("V", "G"))
    annotate(silicon, (273, 44), (273, 55), "signal")
    for k in range(7):
        x = 233 + 9 * k
        circle(silicon, x, 75, 2.6, WHITE, ORANGE, "Channel electron")
        line(silicon, (x - 1.5, 75), (x + 1.5, 75), ORANGE, 0.7, "Negative charge")
    annotate(silicon, (255, 85), (225, 85), "signal", ORANGE)
    annotate(silicon, (265, 85), (295, 85), "signal", ORANGE)
    label(silicon, 222, 98, sub("(1 − α)Q", "ch"), ORANGE)
    label(silicon, 299, 98, sub("αQ", "ch"), ORANGE)
    label(silicon, 260, 110, "p substrate")
    label(q, 260, 133, sub("Q", "ch") + [(" < 0,    0 ≤ α ≤ 1", False)])
    label(q, 260, 146, sub("ΔV", "CI") + sub(" = αQ", "ch") + sub(" / C", "Σ"), ORANGE)
    label(q, 260, 162, "(b)  Channel charge injection", size=8.5)


def _divider(parent, ft, total):
    q = group(parent, "Gate overlap after isolation")
    swing = GATE_AT_ISOLATION
    pulse(
        q,
        348,
        17,
        47,
        21,
        [(0, swing), (1, swing), (1, 0), (2, 0)],
        INK,
        "Residual gate swing",
        guides=(1,),
        baseline=swing,
        limits=(0, GATE_HIGH),
    )
    start = 38 - 21 * swing / GATE_HIGH
    annotate(q, (389, start + 0.5), (389, 37.5), "dimension", INK)
    label(q, 408, (start + 38) / 2, sub("ΔV", "G,off"))
    label(q, 369, 8, "After isolation", size=7.1)
    _step(q, 431, 51, ft, total, BLUE, "FT")
    line(q, (361, 65), (406.4, 65))
    circle(q, 361, 65)
    label(q, 364, 55, sub("V", "G"))
    cap(q, 409, 65, vertical=False, c=BLUE)
    label(q, 409, 55, sub("C", "OV"), BLUE)
    line(q, (411.6, 65), (491, 65))
    circle(q, 491, 65)
    label(q, 489, 55, sub("V", "H"))
    _storage(q, 460, 94, 65, 117)
    line(q, (361, 94), (391, 94))
    circle(q, 361, 94)
    label(q, 364, 84, sub("V", "IN"))
    route(q, [(407, 94), (427, 94), (427, 65)])
    dot(q, 427, 65)
    switch(q, 399, 94)
    label(q, 399, 106, sub("M", "S") + [(" off", False)])
    label(q, 424, 133, sub("ΔV", "G,off") + [(" < 0", False)])
    label(
        q,
        424,
        146,
        sub("ΔV", "FT") + sub(" = (C", "OV") + sub(" / C", "Σ") + sub(")ΔV", "G,off"),
        BLUE,
    )
    label(q, 424, 162, "(c)  Clock feedthrough", size=8.5)


def charge():
    """Combine the circuit, a carrier partition sketch and its capacitive divider."""
    # Illustrative values only. Total charge is conserved at the floating node.
    ci, ft, total = turn_off(-20e-15, 0.5, 1e-12, 12e-15, -GATE_AT_ISOLATION)
    prs, g = canvas(172)
    _sampler(g, total)
    _partition(g, ci, total)
    _divider(g, ft, total)
    return prs
