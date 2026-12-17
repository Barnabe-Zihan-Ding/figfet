"""LDO load-step response from a second-order output impedance and finite ramps.

Time is in microseconds, current in mA and voltage in mV. Each transition uses
its own local damping rate. The two traces illustrate a behavioral model, not
measurements. Recovery is measured from ramp completion to the final crossing
of the band around the new DC voltage.
"""

import cmath
import math

from plot_grid import draw_grid, reserve
from symbols import (
    BLUE,
    GREY,
    INK,
    ORANGE,
    WHITE,
    arrow,
    canvas,
    circle,
    dashed,
    group,
    label,
    path,
    sub,
)

LOW, HIGH = 5.0, 105.0
V_LIGHT = 1200.0
R_DC = 0.04  # ohm
C_OUT = 0.33  # microfarads
BAND = 2.0
OMEGA = math.tau * 0.65  # damped angular frequency, rad/us
RAMP = (0.16, 0.12)
DAMPING = (2.10, 1.72)  # inverse microseconds


def load_current(t, rising):
    """Linear 0–100% change with t = 0 at the onset of the transition."""
    f = min(1.0, max(0.0, t / RAMP[not rising]))
    return LOW + (HIGH - LOW) * (f if rising else 1 - f)


def dc_voltage(current):
    return V_LIGHT - R_DC * (current - LOW)


def output_voltage(t, rising):
    """Integrate the ideal current-step response over a finite linear edge.

    Zout(s) = (s/Cout + Rdc*w0²) / (s² + 2*a*s + w0²)
    with w0² = a² + OMEGA². The load perturbs the output by −Zout * I.
    """
    a = DAMPING[not rising]
    duration = RAMP[not rising]
    pole = complex(-a, OMEGA)
    coefficient = complex(-R_DC, -(1 / C_OUT - a * R_DC) / OMEGA)

    def integral(u):
        if u <= 0:
            return 0.0
        return R_DC * u + (coefficient * (cmath.exp(pole * u) - 1) / pole).real

    delta = (HIGH - LOW) if rising else (LOW - HIGH)
    transient = (integral(t) - integral(t - duration)) / duration
    return dc_voltage(LOW if rising else HIGH) - delta * transient


def load_metrics(rising):
    """Return time and magnitude of the peak, last band entry and recovery time."""
    edge = RAMP[not rising]
    old = dc_voltage(LOW if rising else HIGH)
    target = dc_voltage(HIGH if rising else LOW)

    # After the edge, the derivative is a decaying sinusoid. Bracket its
    # first zero between ramp completion and half a damped period later.
    def derivative_sign(t):
        z = complex(-DAMPING[not rising], OMEGA)
        k = complex(-R_DC, -(1 / C_OUT - DAMPING[not rising] * R_DC) / OMEGA)
        return (k * cmath.exp(z * t) * (1 - cmath.exp(-z * edge))).real

    lo, hi = edge, edge + math.pi / OMEGA
    for _ in range(60):
        mid = (lo + hi) / 2
        if derivative_sign(mid) > 0:
            lo = mid
        else:
            hi = mid
    peak = (lo + hi) / 2
    magnitude = abs(output_voltage(peak, rising) - old)
    lo = peak
    half_period = math.pi / OMEGA
    while abs(output_voltage(lo + half_period, rising) - target) > BAND:
        lo += half_period
    hi = lo + half_period
    for _ in range(60):
        mid = (lo + hi) / 2
        if abs(output_voltage(mid, rising) - target) > BAND:
            lo = mid
        else:
            hi = mid
    entry = (lo + hi) / 2
    return peak, magnitude, entry, entry - edge


def _frame(g, left, right, top, bottom, ticks, title):
    path(
        g,
        [(left, top), (right, top), (right, bottom), (left, bottom), (left, top)],
        INK,
        0.96,
        "Axes",
    )
    for y, v in ticks:
        label(g, left - 13, y, f"{v:g}", size=7.1)
    label(g, left - 29, (top + bottom) / 2, title)
    g[-1].rotation = 270


def _panel(g, left, rising):
    right = left + 206

    def x(t):
        return left + (t + 0.5) * (right - left) / 3.5

    def y(v):
        return 148 - (v - 1198) * 1.21

    def i(amp):
        return 52 - (amp - 55) * 0.31

    edge = RAMP[not rising]
    old = dc_voltage(LOW if rising else HIGH)
    target = dc_voltage(HIGH if rising else LOW)
    peak, dv, entry, recovery = load_metrics(rising)
    ypk = y(output_voltage(peak, rising))
    title = "(a)  Load increase" if rising else "(b)  Load release"
    label(g, x(1.25), 10, title, size=8.5)
    a = group(g, "Load current")
    b = group(g, "Output voltage")
    for n in range(-1, 7):
        t = n / 2
        label(b, x(t), 220, f"{t:g}".replace("-", "−"), size=7.1)
    label(b, x(1.25), 233, "Time (µs)")
    yticks = [(y(v), v) for v in range(1160, 1241, 20)]
    tick_x = [x(n/2) for n in range(-1,7)]
    draw_grid(a, (left,26,right,78),tick_x,[i(LOW),i(HIGH)],transient=True)
    draw_grid(b, (left,85,right,211),tick_x,[h for h,_ in yticks],transient=True)
    reserve(a, x(0.95), i(37 if rising else 73), 50)
    reserve(a, x(2.15), i(55), 31)
    reserve(b, x((edge + entry) / 2), 102 if rising else 201, 71)
    reserve(b, x(0.04), ypk + (7.5 if rising else -7.5), 32)
    reserve(b, x(2.47), 182 if rising else 128, 48)
    _frame(
        a, left, right, 26, 78, [(i(v), v) for v in (LOW, HIGH)], sub("I", "LOAD") + [(" (mA)", 0)]
    )
    _frame(b, left, right, 85, 211, yticks, sub("V", "OUT") + [(" (mV)", 0)])
    for t in [0, edge]:
        dashed(a, (x(t), 26), (x(t), 78), GREY, 0.52)
    dashed(
        b, (x(edge), 85 if rising else y(old)), (x(edge), y(old) if rising else 211), GREY, 0.52
    )
    path(
        a,
        [(x(t), i(load_current(t, rising))) for t in (-0.5, 0, edge, 3)],
        ORANGE,
        1.24,
        "Finite load edge",
    )
    # The edge itself is narrow. Put the label in clear space and extend
    # its leader to the mid-ramp point.
    direction = "Rise" if rising else "Fall"
    pos = i(37 if rising else 73)
    label(a, x(0.95), pos, f"{direction}   {edge * 1000:g} ns", ORANGE)
    arrow(a, (x(0.53), pos), (x(edge / 2) + 2, i(55)), ORANGE, 0.65, 3.4)
    dashed(
        a, (x(edge), i(LOW if rising else HIGH)), (x(2.67), i(LOW if rising else HIGH)), GREY, 0.45
    )
    arrow(a, (x(2.67), i(HIGH) + 1), (x(2.67), i(LOW) - 1), INK, 0.58, 3.6, True)
    label(a, x(2.15), i(55), f"{HIGH - LOW:g} mA")
    measure_y = 109 if rising else 194
    dashed(b, (x(entry), measure_y), (x(entry), y(output_voltage(entry, rising))), INK, 0.6)
    arrow(b, (x(edge), measure_y), (x(entry), measure_y), INK, 0.65, 3.7, True)
    label(
        b,
        x((edge + entry) / 2),
        measure_y - 7 if rising else measure_y + 7,
        f"Recovery   {recovery:.2f} µs",
    )
    for sign in (-1, 1):
        dashed(b, (x(0.8), y(target + sign * BAND)), (right, y(target + sign * BAND)), GREY, 0.55)
    # Include the peak and final crossing as exact vertices in the freeform.
    times = sorted({-0.5, edge, peak, entry, *[j / 150 for j in range(451)]})
    path(b, [(x(t), y(output_voltage(t, rising))) for t in times], BLUE, 1.18, "LDO transient")
    circle(b, x(peak), ypk, 1.65, BLUE, BLUE, "Peak excursion")
    circle(b, x(entry), y(output_voltage(entry, rising)), 1.9, WHITE, BLUE, "Last crossing")
    arrow_x = x(-0.27)
    dashed(b, (arrow_x - 3, ypk), (x(peak) - 1.7, ypk), INK, 0.54)
    arrow(b, (arrow_x, y(old)), (arrow_x, ypk), INK, 0.6, 3.6, True)
    yy = ypk + 7.5 if rising else ypk - 7.5
    label(b, x(0.04), yy, f"{dv:.1f} mV", BLUE)
    mark = x(2.47)
    text_y = 182 if rising else 128
    label(b, mark, text_y, f"{target:g} ± {BAND:g} mV", BLUE)
    arrow(
        b,
        (mark, text_y - 7 if rising else text_y + 7),
        (mark, y(target) + 5 if rising else y(target) - 5),
        BLUE,
        0.6,
        3.5,
    )


def settling():
    """Return a grouped two-panel LDO load-transient figure."""
    prs, g = canvas(244)
    _panel(group(g, "A   Load increase"), 39, True)
    _panel(group(g, "B   Load release"), 289, False)
    return prs
