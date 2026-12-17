"""Low-IF I/Q receiver, image phasor and synthetic complex spectrum.

A 2408 MHz AM carrier and 2400 MHz LO yield an 8 MHz IF. The matched
low-pass filters pass the wanted band and reject the sum-frequency terms.
The I and Q mixers use 2 cos(w_LO t) and -2 sin(w_LO t + phi). After
filtering, Q has a real relative gain g. The combination z = I + jQ
produces A(t) [alpha exp(j theta) + beta exp(-j theta)].

The spectrum is a coherent, rectangular-window synthetic record. The
small complex white noise is added at the output for illustration. IRR
is calculated before noise and checked against both mirrored carriers
and the integrated power of the carrier and four sidebands. The FFT
annotation uses the actual noisy carrier bins.
"""

from cmath import exp
from math import log, log10, cos, sin, tau, radians, degrees, acos, acosh
from random import Random

from colors import DATA
from draw_examples import rgb
from performance import _fft
from plot_grid import draw_grid, reserve
from symbols import (
    BLUE,
    RED,
    INK,
    canvas,
    group,
    label,
    sub,
    line,
    dot,
    circle,
    path,
    block,
    arrow,
    dashed,
    finish_deck,
)

GAIN_DB = -1
PHASE_DEG = 8
GAIN = 10 ** (GAIN_DB / 20)
PHASE = radians(PHASE_DEG)
FS = 64
N = 2048
IF = 8


def coefficients():
    """Coefficients of positive IF and its conjugate, respectively."""
    return (1 + GAIN * exp(-1j * PHASE)) / 2, (1 - GAIN * exp(1j * PHASE)) / 2


def rejection(gain_db, phase_deg):
    g = 10 ** (gain_db / 20)
    x = 2 * g * cos(radians(phase_deg))
    if gain_db == 0 and phase_deg == 0:
        return float("inf")
    return 10 * log10((1 + g * g + x) / (1 + g * g - x))


def spectrum():
    """Complex FFT in dBc per bin, referenced to the positive IF carrier."""
    samples = []
    for k in range(N):
        u = tau * k / FS
        env = 1 + 0.5 * cos(u) + 0.24 * cos(2 * u)
        i = env * cos(IF * u)
        q = env * GAIN * sin(IF * u - PHASE)
        samples.append(complex(i, q))
    ideal = _fft(samples)
    a, b = coefficients()
    idx = IF * N // FS
    assert abs(ideal[idx] / N - a) < 1e-11 and abs(ideal[-idx] / N - b) < 1e-11
    bins = [k * N // FS for k in range(IF - 2, IF + 3)]
    powers = [sum(abs(ideal[side * k]) ** 2 for k in bins) for side in (1, -1)]
    irr = rejection(GAIN_DB, PHASE_DEG)
    assert abs(10 * log10(powers[0] / powers[1]) - irr) < 1e-10
    rng = Random(1226)
    noisy = _fft([v + complex(rng.gauss(0, 0.008), rng.gauss(0, 0.008)) for v in samples])
    return [
        (k * FS / N, 20 * log10(abs(noisy[k] / noisy[idx]))) for k in range(-N // 4, N // 4 + 1)
    ]


def _filter(g, x, y):
    block(g, x - 15, y - 11, 30, 22)
    for i in (-1, 0, 1):
        pts = [(x - 9 + t * 0.45, y + i * 5 - 1.5 * sin(t * tau / 40)) for t in range(41)]
        path(g, pts, INK, 0.79, "Filter response")
    for i in (-1, 0):
        line(g, (x - 4, y + 5 * i + 2), (x + 4, y + 5 * i - 2), INK, 1.08)


def _receiver(root):
    g = group(root, "Quadrature downconversion")
    label(g, 159, 9, "(a)  Low-IF receiver with I/Q imbalance", size=8.3)
    h = group(g, "Antenna and low-noise amplifier")
    path(h, [(8, 57), (16, 70), (24, 57)], INK, 1.08, "Antenna")
    line(h, (16, 57), (16, 82))
    arrow(h, (16, 82), (35, 82))
    path(h, [(35, 65), (67, 82), (35, 99), (35, 65)], INK, 1.14, "LNA")
    label(h, 46, 82, "LNA", size=7.15)
    label(h, 40, 45, "2408 MHz")
    label(h, 40, 33, "RF carrier")
    line(h, (67, 82), (78, 82))
    line(h, (78, 38), (78, 126))
    dot(h, 78, 82)
    h = group(g, "Shared oscillator and quadrature phase")
    circle(h, 163, 82, 10.5, name="Local oscillator")
    path(
        h,
        [(156 + t * 0.35, 82 - 4 * sin(t * tau / 40)) for t in range(41)],
        INK,
        1.05,
        "LO",
    )
    line(h, (152.5, 82), (112, 82))
    dot(h, 112, 82)
    label(h, 163, 65, "2400 MHz")
    label(h, 163, 99, "LO")
    arrow(h, (112, 82), (112, 48))
    line(h, (112, 82), (112, 91))
    block(h, 92, 91, 40, 16, "90° + φ")
    arrow(h, (112, 107), (112, 116))
    for y, name in [(38, "I"), (126, "Q")]:
        h = group(g, name + " downconversion path")
        arrow(h, (78, y), (102, y))
        circle(h, 112, y, 10, name="Mixer")
        for k in (-1, 1):
            line(h, (105, y + 7 * k), (119, y - 7 * k), INK, 1.04, "Multiplier")
        arrow(h, (122, y), (148, y))
        _filter(h, 163, y)
        if name == "I":
            line(h, (178, y), (259, y))
            arrow(h, (259, y), (259, 72))
            label(h, 214, 28, "I")
        else:
            arrow(h, (178, y), (193, y))
            path(
                h,
                [(193, y - 12), (216, y), (193, y + 12), (193, y - 12)],
                BLUE,
                1,
                "Gain",
            )
            label(h, 201, y, "g", BLUE, 8.3)
            arrow(h, (216, y), (228, y), BLUE)
            label(h, 220, y - 11, "Q", BLUE)
            circle(h, 237, y, 9, color=BLUE, name="Complex rotation")
            label(h, 237, y, "j", BLUE, 8.3)
            line(h, (246, y), (259, y), BLUE)
            arrow(h, (259, y), (259, 92), BLUE)
    h = group(g, "Complex IF output")
    circle(h, 259, 82, 10, name="Sum")
    label(h, 259, 82, "Σ", size=8.3)
    arrow(h, (269, 82), (312, 82))
    label(h, 292, 71, "z = I + jQ")
    label(h, 292, 93, "8 MHz")
    label(h, 211, 76, sub("20 log", "10") + [(" g = −1 dB", 0)], BLUE)
    label(h, 211, 89, "φ = 8°", BLUE)
    h = group(g, "AM carrier and four sidebands")
    # A five-line input is the two-tone AM test used in the FFT.
    for k, a in enumerate([0.12, 0.25, 1, 0.25, 0.12]):
        u = 16 + 11 * k
        line(h, (u, 136), (u, 136 - 25 * a), INK, 1.1, "RF spectral line")
        circle(h, u, 136 - 25 * a, 1.05, INK, INK, "RF component")
    line(h, (11, 136), (65, 136))
    label(h, 38, 146, "1 MHz spacing", size=7.1)


def _equation(g, x, y, name, sign, phase):
    obj = label(
        g,
        x,
        y,
        [(name + " = (1 " + sign + " g e", 0), (phase, 0), (") / 2", 0)],
        size=8.3,
    )
    obj.text_frame.paragraphs[0].runs[1]._r.get_or_add_rPr().set("baseline", "28000")


def _phasor(root):
    g = group(root, "Negative-IF phasor")
    label(g, 410, 9, "(b)  Image cancellation", size=8.3)
    left, right, top = 343, 479, 42
    _, b = coefficients()
    end = (left + 2 * b.real * (right - left), top - 2 * b.imag * (right - left))
    arrow(g, (left, top), (right, top), INK, 1.53, 5.65)
    arrow(g, (right, top), end, BLUE, 1.53, 5.65)
    arrow(g, (left, top), end, RED, 1.76, 5.65)
    circle(g, left, top, 1.5, INK, INK, "Origin")
    label(g, 411, 30, "I contribution", INK)
    label(g, 438, 71, "Q contribution", BLUE)
    arrow(g, (436, 64), (432, 51), BLUE, 0.6, 3.3)
    arc = [(right - 64 * cos(t * PHASE / 24), top + 64 * sin(t * PHASE / 24)) for t in range(25)]
    path(g, arc, INK, 0.71, "Phase error")
    label(g, 398, 65, "φ")
    arrow(g, (402, 62), (414, 52), INK, 0.6, 3.2)
    label(g, 352, 74, "Residual β", RED)
    arrow(g, (350, 67), (350, 55), RED, 0.61, 3.2)
    _equation(g, 410, 98, "α", "+", "−jφ")
    _equation(g, 410, 116, "β", "−", "jφ")
    irr = rejection(GAIN_DB, PHASE_DEG)
    label(
        g,
        410,
        139,
        sub("IRR = 20 log", "10") + [(f" |α / β| = {irr:.2f} dB", 0)],
        size=8.3,
    )


def _plot(root):
    g = group(root, "Complex AM spectrum")
    label(g, 173, 165, "(c)  Synthetic complex IF spectrum", size=8.3)

    def x(f):
        return 174 + 8.625 * f

    def y(d):
        return 190 - d * 101 / 120

    data = spectrum()
    assert min(row[1] for row in data) > -120
    draw_grid(
        g,
        (36, 180, 312, 291),
        [x(f) for f in range(-16, 17, 4)],
        [y(d) for d in range(0, -121, -20)],
    )
    reserve(g, 204, 200, 37)
    reserve(g, 105, 197, 27)
    reserve(g, 285, 197, 35)
    for f in range(-16, 17, 4):
        label(g, x(f), 300, str(f).replace("-", "−"), size=7.1)
    for d in range(0, -121, -20):
        label(g, 23, y(d), str(d).replace("-", "−"), size=7.1)
    for side, ink in [(-1, RED), (1, BLUE)]:
        pts = [(x(f), y(d)) for f, d in data if f * side >= 0]
        path(g, pts, ink, 0.52, "Image" if side < 0 else "Wanted")
    path(g, [(36, 180), (312, 180), (312, 291), (36, 291), (36, 180)], INK, 0.96, "Frame")
    irr = -dict(data)[-IF]
    dashed(g, (x(-8), y(-irr)), (174, y(-irr)), INK)
    dashed(g, (x(8), y(0)), (174, y(0)), INK)
    arrow(g, (174, y(0)), (174, y(-irr)), INK, 0.7, 3.8, True)
    label(g, 204, 200, f"{irr:.2f} dB")
    label(g, 105, 197, "Image", RED, size=8.3)
    label(g, 285, 197, "Wanted", BLUE, size=8.3)
    label(g, 10, 235, "Magnitude (dBc)").rotation = 270
    label(g, 174, 313, "Complex IF frequency (MHz)")


def _map(root):
    g = group(root, "Gain and phase tolerance")
    label(g, 416, 165, "(d)  Image rejection (dB)", size=8.3)

    def x(p):
        return 410 + 3.75 * p

    def y(d):
        return 235.5 - 22.2 * d

    shades = [s[1:] for s in DATA["raster_samples"]["settling_surface"]]
    draw_grid(
        g,
        (350, 180, 470, 291),
        [x(p) for p in range(-16, 17, 8)],
        [y(d) for d in range(-2, 3)],
    )
    levels = [18, 20, 22, 24, 26, 28, 30, 32, 34]
    for level, ink in zip(levels, shades):
        r = 10 ** (level / 10)
        c = (r - 1) / (r + 1)
        phi = acos(c)
        pts = []
        for k in range(161):
            t = tau * k / 160
            p = phi * cos(t)
            d = 20 * acosh(max(1, cos(p) / c)) / log(10)
            assert abs(rejection(d, degrees(p)) - level) < 1e-9
            pts.append((x(degrees(p)), y(d if k < 80 else -d)))
        region = path(g, pts, "594777", 0.43, str(level) + " dB", True)
        region.fill.fore_color.rgb = rgb(ink)
    for p in [-16, -8, 0, 8, 16]:
        label(g, x(p), 300, str(p).replace("-", "−"), size=7.1)
        line(g, (x(p), 288), (x(p), 291))
    for d in [-2, -1, 0, 1, 2]:
        label(g, 341, y(d), str(d).replace("-", "−"), size=7.1)
        line(g, (350, y(d)), (353, y(d)))
    path(
        g,
        [(350, 180), (470, 180), (470, 291), (350, 291), (350, 180)],
        INK,
        0.96,
        "Frame",
    )
    label(g, 329, 235, "Q gain error (dB)").rotation = 270
    label(g, 410, 313, "Phase error (°)")
    px, py = x(PHASE_DEG), y(GAIN_DB)
    dashed(g, (350, py), (px, py), INK, 0.65)
    dashed(g, (px, py), (px, 291), INK, 0.65)
    circle(g, px, py, 2.85, RED, INK, "Selected mismatch")
    for k, ink in enumerate(shades):
        b = 291 - k * 12.33
        path(
            g,
            [(477, b), (484, b), (484, b - 12.33), (477, b - 12.33)],
            ink,
            0.16,
            "IRR band",
            True,
        )
        label(g, 493, b, str(levels[k]), size=7.1)
    path(g, [(477, 180), (484, 180), (484, 291), (477, 291), (477, 180)], INK, 0.7, "Key")


def quadrature():
    prs, root = canvas(323)
    _receiver(root)
    _phasor(root)
    _plot(root)
    _map(root)
    return prs


if __name__ == "__main__":
    finish_deck(quadrature()).save("quadrature.pptx")
