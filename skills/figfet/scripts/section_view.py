"""Reverse-biased n-well photodiode and transimpedance readout.

The section is schematic, not a mask layout. The anode is a grounded
substrate tap. A positive VREF holds the n-well above the substrate. The
carrier arrows show particle motion, whereas IPH is conventional current.
For monochromatic illumination, eta denotes external quantum efficiency,
q the positive elementary charge and PIN the incident optical power.
The DC signal relation assumes a linear ideal amplifier, fixed bias and
negligible dark current. No process values or measured data are implied.
"""

import math

from symbols import (
    BLUE,
    INK,
    RED,
    WHITE,
    amp,
    arrow,
    block,
    canvas,
    cap,
    circle,
    dot,
    down,
    ground,
    group,
    label,
    line,
    path,
    resistor,
    route,
    sub,
)


def _region(g, left, right, top, bottom, radius, name):
    """Round only buried corners. The top edge is the shared Si surface."""
    pts = [(left, top)]
    for cx, start in [(left + radius, math.pi), (right - radius, math.pi / 2)]:
        for i in range(13):
            theta = start - i * math.pi / 24
            pts.append((cx + radius * math.cos(theta), bottom - radius + radius * math.sin(theta)))
    pts.append((right, top))
    path(g, pts, INK, 1.008, name)


def _sup(g, x, y, symbol, sign, color=INK):
    obj = label(g, x, y, [(symbol, False), (sign, False)], color)
    obj.text_frame.paragraphs[0].runs[1]._r.get_or_add_rPr().set("baseline", "29500")


def _detector(g):
    silicon = group(g, "Silicon and ohmic contacts")
    route(silicon, [(8, 50), (8, 157), (239, 157), (239, 50)], w=1.008)
    line(silicon, (5, 50), (242, 50), INK, 1.008, "Surface")
    _region(silicon, 61, 228, 50, 107, 11, "N-well")
    label(silicon, 84, 81, "N-well")
    label(silicon, 49, 133, "P-substrate")
    for x, kind, text, bias in [(34, "P", "Anode", "A"), (202, "N", "Cathode", "K")]:
        contact = group(silicon, text)
        _region(contact, x - 14, x + 14, 50, 64, 6, kind + " diffusion")
        _sup(contact, x, 56.6, kind, "+")
        block(contact, x - 9, 47, 18, 3)
        line(contact, (x, 26), (x, 47), INK, 1.008, "Metal")
        label(contact, x, 10, text)
        label(contact, x, 20, sub("V", bias))

    carriers = group(g, "Photon absorption and carrier drift")
    label(carriers, 100, 10, sub("Incident light P", "IN"), RED)
    for x in (80, 92):
        arrow(carriers, (x, 20), (x + 13, 59), RED, 1.008, 4.6)
    # A single absorption event near the reverse-biased junction.
    arrow(carriers, (104, 20), (131, 101), RED, 1.008, 4.6)
    label(carriers, 136, 77, "hν", RED)
    circle(carriers, 133, 107, 1.5, RED, RED, "Electron-hole pair")
    arrow(carriers, (135, 104), (154, 84), RED, 1.008, 4.6)
    arrow(carriers, (131, 110), (111, 132), RED, 1.008, 4.6)
    _sup(carriers, 158, 78, "e", "−", RED)
    _sup(carriers, 106, 139, "h", "+", RED)

    storage = group(g, "Junction capacitance")
    for s in (-1, 1):
        y = 97 + s * 2.6
        line(storage, (181, y), (191, y), BLUE, 1.008, "Plate")
        line(storage, (186, y), (186, 97 + s * (16 if s < 0 else 27)), BLUE, 1.008)
    label(storage, 202, 97, sub("C", "J"), BLUE)
    label(storage, 186, 138, "Junction capacitance", BLUE)
    label(g, 123, 172, "(a)  Carrier collection")


def _readout(g):
    conversion = group(g, "Monochromatic photoresponse")
    label(conversion, 294, 35, sub("I", "PH") + [(" =", False)], RED)
    label(conversion, 321, 28, sub("ηqP", "IN"), RED)
    line(conversion, (307, 35), (335, 35), RED, 0.8, "Fraction")
    label(conversion, 321, 42, "hν", RED)

    model = group(g, "Photodiode equivalent")
    # Parallel branches run from K (top) to A (bottom). The cathode bar
    # faces the summing node. Photocurrent flows opposite to diode forward current.
    route(model, [(271, 81), (271, 106)])
    circle(model, 271, 116, 10, WHITE, RED, "Photocurrent")
    down(model, 271, 109.6, 12.8, RED)
    label(model, 289, 116, sub("I", "PH"), RED)
    route(model, [(271, 126), (271, 145), (353, 145), (353, 118.6)])
    line(model, (353, 113.4), (353, 81))
    cap(model, 353, 116, c=BLUE)
    label(model, 368, 116, sub("C", "J"), BLUE)
    line(model, (312, 81), (312, 111))
    line(model, (306, 111), (318, 111), INK, 1.2, "Cathode")
    path(model, [(306, 121), (318, 121), (312, 111), (306, 121)], INK, 0.95, "Diode")
    line(model, (312, 121), (312, 156))
    ground(model, 312, 156)
    label(model, 326, 116, sub("D", "J"))
    label(model, 292, 155, sub("V", "A") + [(" = 0", False)])
    dot(model, 312, 145)
    label(model, 311, 70, sub("V", "K") + [(" ≈ V", False), ("REF", True)])

    tia = group(g, "Transimpedance amplifier")
    amp(tia, 413, 90, plus_top=False, title="A")
    line(tia, (271, 81), (413, 81))
    for x in (312, 353, 382):
        dot(tia, x, 81)
    line(tia, (391, 99), (413, 99))
    circle(tia, 391, 99)
    label(tia, 392, 109, sub("V", "REF"))
    line(tia, (447, 90), (489, 90))
    circle(tia, 489, 90)
    label(tia, 489, 80, sub("V", "O"))

    fb = group(tia, "Parallel feedback")
    route(fb, [(382, 81), (382, 24), (421.4, 24)])
    route(fb, [(426.6, 24), (466, 24), (466, 90)])
    cap(fb, 424, 24, vertical=False)
    label(fb, 424, 11, sub("C", "F"))
    resistor(fb, 424, 51, vertical=False)
    line(fb, (382, 51), (411, 51))
    line(fb, (437, 51), (466, 51))
    label(fb, 424, 40, sub("R", "F"))
    for x, y in [(382, 51), (466, 51), (466, 90)]:
        dot(fb, x, y)
    label(
        tia,
        436,
        138,
        sub("V", "O")
        + [
            (" ≈ V", False),
            ("REF", True),
            (" + I", False),
            ("PH", True),
            ("R", False),
            ("F", True),
        ],
    )
    label(g, 380, 172, "(b)  Transimpedance readout")


def section_view():
    """Return a grouped native PowerPoint with matched physical and electrical labels."""
    prs, g = canvas(183)
    _detector(group(g, "N-well photodiode cross section"))
    _readout(group(g, "DC readout"))
    return prs
