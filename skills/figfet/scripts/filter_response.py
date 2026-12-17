"""Ideal fully differential active-RC low-pass, with independent flow overlays."""

import math
from plot_grid import draw_grid, reserve
from symbols import (
    INK,
    WHITE,
    RED,
    BLUE,
    canvas,
    group,
    label,
    line,
    route,
    path,
    resistor,
    cap,
    block,
    circle,
    dot,
    signal_path,
    sub,
    dashed,
    annotate,
)

R_IN = 10e3
R_F = 20e3
C_F = 2e-12


def response(f):
    """Differential transfer Vout,d/Vin,d for a virtual differential short."""
    return (R_F / R_IN) / (1 + 1j * math.tau * f * R_F * C_F)


def _circuit(g):
    q = group(g, "Differential active-RC filter")
    block(q, 124, 81, 64, 80, c=INK)
    label(q, 156, 121, "FDA", size=8.5)
    for s, col in [(-1, RED), (1, BLUE)]:
        upper = s < 0
        side = group(q, "Upper loop" if upper else "Lower loop")
        y = 121 + s * 27
        # Each output returns to the input of opposite sign.
        plus, minus = ("+", "−") if upper else ("−", "+")
        label(side, 131, y, plus, size=8.4)
        label(side, 181, y, minus, size=8.4)
        line(side, (11, y), (32, y))
        circle(side, 11, y)
        label(side, 14, y + s * 11, sub("V", "IN" + plus))
        resistor(side, 45, y, False)
        label(side, 45, y + s * 13, sub("R", "IN"))
        line(side, (58, y), (124, y))
        line(side, (188, y), (292, y))
        circle(side, 292, y)
        label(side, 284, y + s * 11, sub("V", "O" + minus))
        for xx in (78, 234):
            dot(side, xx, y)
        outer, inner = 121 + s * 109, 121 + s * 76
        for t in (-1, 1):
            xx = 156 + t * 78
            route(side, [(xx, y), (xx, outer), (156 + t * 2.6, outer)])
            line(side, (xx, inner), (156 + t * 13, inner))
            dot(side, xx, inner)
        cap(side, 156, outer, False)
        resistor(side, 156, inner, False)
        label(side, 156, outer - s * 11, sub("C", "F"))
        label(side, 156, inner + s * 11, sub("R", "F"))
        # Reserve a dedicated channel between the feedback element and FDA.
        signal_path(side, [(21, y - 8 * s), (70, y - 8 * s)], col)
        signal_path(side, [(96, 121 + 51 * s), (216, 121 + 51 * s)], col)
        signal_path(
            side,
            [
                (226, y + 5 * s),
                (226, 121 + 62 * s),
                (86, 121 + 62 * s),
                (86, y + 5 * s),
            ],
            col,
        )
    for xx, tag, value in [
        (45, "IN", f"{R_IN / 1000:g} kΩ"),
        (254, "F", f"{R_F / 1000:g} kΩ"),
    ]:
        label(q, xx, 121, sub("R", tag) + [(f" = {value}", 0)])
    label(q, 254, 133, sub("C", "F") + [(f" = {C_F * 1e12:g} pF", 0)])
    label(q, 152, 247, "(a)  Differential signal and feedback paths", size=8.5)


def _bode(g):
    q = group(g, "Ideal differential response")
    fc = 1 / (math.tau * R_F * C_F)

    def x(f):
        return 334 + 160 * (math.log10(f) - 5) / 3

    for mag in [True, False]:
        panel = group(q, "Gain" if mag else "Phase")
        top, bottom = (22, 102) if mag else (137, 217)
        lo, hi, step = (-30, 10, 10) if mag else (-90, 0, 30)

        def y(v):
            return bottom - (bottom - top) * (v - lo) / (hi - lo)

        def val(f):
            h = response(f)
            return 20 * math.log10(abs(h)) if mag else math.degrees(math.atan2(h.imag, h.real))

        draw_grid(
            panel,
            (334, top, 494, bottom),
            [x(f) for f in [1e5, 1e6, 1e7, 1e8]],
            [y(v) for v in range(lo, hi + 1, step)],
            log_x=(5, 8),
        )
        if mag:
            reserve(panel, 374, 74, 56)
            reserve(panel, 467, 34, 48)
        else:
            reserve(panel, 382, 197, 21)
        for v in range(lo, hi + 1, step):
            label(panel, 322, y(v), str(v).replace("-", "−"), size=7.1)
        for f in [1e5, 1e6, 1e7, 1e8]:
            label(panel, x(f), bottom + 8, f"{f / 1e6:g}", size=7.1)
        path(
            panel,
            [(334, top), (494, top), (494, bottom), (334, bottom), (334, top)],
            INK,
            0.96,
            "Axes",
        )
        label(
            panel,
            413,
            top - 12,
            "Differential gain (dB)" if mag else "Phase (°)",
            size=8.4,
        )
        px, py = x(fc), y(val(fc))
        dashed(panel, (px, top), (px, bottom), INK, 0.5)
        pts = [(x(f), y(val(f))) for f in (10 ** (5 + i / 80) for i in range(241))]
        path(panel, pts, BLUE, 1.12, "Ideal response")
        circle(panel, px, py, 1.75, WHITE, BLUE, "Corner")
        if mag:
            label(panel, 374, 74, sub("f", "P") + [(f" = {fc / 1e6:.2f} MHz", 0)], BLUE)
            annotate(panel, (397, 68), (px - 2, py + 3), "leader", BLUE)
            label(panel, 467, 34, "−20 dB/dec")
            annotate(
                panel,
                (469, 40),
                (468, y(val(10 ** (5 + (468 - 334) * 3 / 160))) - 2),
                "leader",
            )
        else:
            dashed(panel, (334, py), (px, py), INK, 0.56)
            label(panel, 382, 197, "−45°", BLUE)
            annotate(panel, (393, 194), (px - 2, py + 2), "leader", BLUE)
    label(q, 409, 239, "Frequency (MHz)")
    label(q, 409, 250, "(b)  Ideal closed-loop response", size=8.4)


def filter_response():
    prs, g = canvas(259)
    _circuit(g)
    _bode(g)
    return prs
