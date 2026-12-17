#!/usr/bin/env python3
"""Build two original, analytic figures with editable PowerPoint primitives."""

import argparse
import json
import math
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Pt

from artwork_text import require_english
from check_wiring import audit

from colors import INK, WHITE, BLUE, RED

W, H = 504, 180  # design points at publication size
SCALE = 2  # working size for editing on screen


def unit(x):
    return Pt(x * SCALE)


def rgb(value):
    return RGBColor.from_string(value)


def group(parent, name):
    result = parent.add_group_shape()
    result.name = name
    return result.shapes


def stroke(shape, name, color, width):
    shape.name = name
    shape.shadow.inherit = False
    for effect in shape._element.xpath("./p:style/a:effectRef"):
        effect.set("idx", "0")
    shape.line.color.rgb = rgb(color)
    shape.line.width = unit(width)
    return shape


def line(g, a, b, color=INK, width=0.75, name="Wire"):
    return stroke(
        g.add_connector(MSO_CONNECTOR.STRAIGHT, *map(unit, (*a, *b))), name, color, width
    )


def path(g, pts, color, width, name, filled=False):
    # A single freeform keeps a trace editable as one vector.
    xy = [(unit(x), unit(y)) for x, y in pts]
    builder = g.build_freeform(*xy[0])
    builder.add_line_segments(xy[1:], close=filled)
    obj = builder.convert_to_shape()
    if filled:
        obj.fill.solid()
        obj.fill.fore_color.rgb = rgb(color)
    else:
        obj.fill.background()
    return stroke(obj, name, color, width)


def circle(g, x, y, r=1.65, fill=WHITE, color=INK, name="Port"):
    obj = g.add_shape(MSO_SHAPE.OVAL, *map(unit, (x - r, y - r, 2 * r, 2 * r)))
    obj.fill.solid()
    obj.fill.fore_color.rgb = rgb(fill)
    return stroke(obj, name, color, 0.82)


def label(g, x, y, text, color=INK, size=7.8, width=None):
    """A tuple of (text, is_subscript) pairs permits mixed baselines."""
    runs = [(text, False)] if isinstance(text, str) else text
    # One print scale across sheets. Only axis ticks and panel headings differ.
    size = 8.2 if size >= 8.3 else (7.1 if size <= 7.2 and isinstance(text, str) else 7.65)
    title = "".join(t for t, _ in runs)
    require_english(title)
    # Keep coordinates bit-for-bit stable across Python's different float sums.
    span = 0.0
    for part, lowered in runs:
        span += len(part) * size * (0.50 if lowered else 0.67)
    w = width or max(12, span + 5)
    obj = g.add_textbox(*map(unit, (x - w / 2, y - size * 0.8, w, size * 1.6)))
    obj.name = title
    frame = obj.text_frame
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.word_wrap = False
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame.margin_top = frame.margin_bottom = frame.margin_left = frame.margin_right = 0
    p = frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    for value, sub in runs:
        run = p.add_run()
        run.text = value
        run.font.name = "Arial"
        run.font.bold = True
        run.font.italic = False
        run.font.size = unit(size)
        run.font.color.rgb = rgb(color)
        if sub:
            run._r.get_or_add_rPr().set("baseline", "-15500")
    return obj


def sub(base, suffix):
    return [(base, False), (suffix, True)]


def down(g, x, y, length, color):
    line(g, (x, y), (x, y + length - 3), color, 1.05, "Current")
    path(
        g,
        [(x - 1.8, y + length - 4), (x + 1.8, y + length - 4), (x, y + length)],
        color,
        0.35,
        "Direction",
        True,
    )


def ground(g, x, y):
    for i, half in enumerate((4.6, 2.85, 1.15)):
        line(g, (x - half, y + 2.7 * i), (x + half, y + 2.7 * i), INK, 1.3, "Ground")


def resistor(g, x, y, vertical=True):
    points = (
        [(-13, 0), (-8, 0)]
        + [(k * 2.6 - 6.5, 3.35 * (-1) ** k) for k in range(6)]
        + [(8, 0), (13, 0)]
    )
    path(
        g,
        [(x + b, y + a) if vertical else (x + a, y + b) for a, b in points],
        INK,
        1.17,
        "Resistor",
    )


def mos(g, x, y, side, number, pmos=False):
    from symbols import fet

    dev = group(g, "M" + number)
    fet(dev, x, y, pmos, side)
    label(dev, x - side * 12, y + 1, sub("M", number))


def wiring(g, spec):
    from symbols import dot

    errors = audit(spec)
    if errors:
        raise ValueError(errors)
    wires = group(g, "Conductors")
    for pts in spec["wires"]:
        for a, b in zip(pts, pts[1:]):
            if [a, b] in spec.get("rails", []):
                line(wires, a, b, INK, 1.45, "Supply rail")
            else:
                line(wires, a, b)
    for x, y in spec["dots"]:
        dot(wires, x, y)


def pair(g):
    from symbols import source

    spec = dict(
        expected={
            "VDD.L": "dd",
            "VDD.R": "dd",
            "R1.h": "dd",
            "R2.h": "dd",
            "R1.l": "o1",
            "M1.d": "o1",
            "OUT1": "o1",
            "R2.l": "o2",
            "M2.d": "o2",
            "OUT2": "o2",
            "IN1": "in1",
            "M1.g": "in1",
            "IN2": "in2",
            "M2.g": "in2",
            "M1.s": "tail",
            "M2.s": "tail",
            "IT.h": "tail",
            "IT.l": "gnd",
            "GND": "gnd",
        },
        pins={
            "VDD.L": [60, 19],
            "VDD.R": [164, 19],
            "R1.h": [65, 25],
            "R2.h": [159, 25],
            "R1.l": [65, 51],
            "M1.d": [65, 84],
            "OUT1": [18, 61],
            "R2.l": [159, 51],
            "M2.d": [159, 84],
            "OUT2": [206, 61],
            "IN1": [18, 92],
            "M1.g": [50, 92],
            "IN2": [206, 92],
            "M2.g": [174, 92],
            "M1.s": [65, 100],
            "M2.s": [159, 100],
            "IT.h": [112, 124],
            "IT.l": [112, 144],
            "GND": [112, 151],
        },
        wires=[
            [[60, 19], [164, 19]],
            [[65, 25], [65, 19]],
            [[159, 25], [159, 19]],
            [[65, 51], [65, 84]],
            [[159, 51], [159, 84]],
            [[18, 61], [65, 61]],
            [[206, 61], [159, 61]],
            [[18, 92], [50, 92]],
            [[206, 92], [174, 92]],
            [[65, 100], [65, 113], [159, 113], [159, 100]],
            [[112, 113], [112, 124]],
            [[112, 144], [112, 151]],
        ],
        rails=[[[60, 19], [164, 19]]],
        dots=[[65, 19], [159, 19], [65, 61], [159, 61], [112, 113]],
    )
    wiring(g, spec)
    label(g, 112, 8, sub("V", "DD"))
    for side, x, num, c in [(-1, 65, "1", BLUE), (1, 159, "2", RED)]:
        branch = group(g, "Branch " + num)
        resistor(branch, x, 38)
        label(branch, x + side * 14, 38, sub("R", "D"))
        mos(branch, x, 92, side, num)
        for y, suffix in [(61, "O" + num), (92, num)]:
            circle(branch, x + side * 47, y)
            label(branch, x + side * 39, y - 9, sub("V", suffix))
        down(branch, x - side * 8, 59, 18, c)
        label(branch, x - side * 17, 68, sub("I", num), c)
    source(g, 112, 134)
    label(g, 130, 134, sub("I", "T"))
    ground(g, 112, 151)
    label(g, 112, 171, "(a)  Differential pair", size=8.5)
    return spec


def sampler(g):
    from symbols import grid_cap, switch

    spec = dict(
        expected={
            "IN": "in",
            "S.l": "in",
            "S.r": "s",
            "R.l": "s",
            "R.r": "out",
            "C.h": "out",
            "OUT": "out",
            "C.l": "gnd",
            "GND": "gnd",
        },
        pins={
            "IN": [17, 60],
            "S.l": [52, 60],
            "S.r": [70, 60],
            "R.l": [99, 60],
            "R.r": [125, 60],
            "C.h": [162, 95],
            "OUT": [207, 60],
            "C.l": [162, 101],
            "GND": [162, 126],
        },
        wires=[
            [[17, 60], [52, 60]],
            [[70, 60], [99, 60]],
            [[125, 60], [207, 60]],
            [[162, 60], [162, 95]],
            [[162, 101], [162, 126]],
        ],
        dots=[[162, 60]],
    )
    wiring(g, spec)
    sw = group(g, "Sampling switch")
    for x, contact in ((52, 53), (70, 69)):
        line(sw, (x, 60), (contact, 60), INK, 0.75, "Switch lead")
    switch(sw, 61, 60)
    label(sw, 61, 39, sub("Φ", "S"), BLUE)
    resistor(g, 112, 60, False)
    label(g, 112, 45, sub("R", "S"))
    for x, s in [(17, "IN"), (207, "H")]:
        circle(g, x, 60)
        label(g, x, 49, sub("V", s))
    hold = group(g, "Hold capacitor")
    grid_cap(hold, 162, 98)
    label(hold, 176, 98, sub("C", "H"))
    ground(g, 162, 126)
    label(g, 77, 108, [("τ = R", 0), ("S", 1), ("C", 0), ("H", 1)], BLUE, 9)
    label(g, 112, 171, "(a)  Sampling network", size=8.5)
    return spec


def plot(g, kind):
    pair_mode = kind == "pair"
    left, right, top, bottom = 273, 486, 17, 129

    def xy(t, y):
        return left + t * (right - left), bottom - y * (bottom - top)

    from plot_grid import draw_grid, reserve

    axes = group(g, "Axes")
    ticks = ["−6", "−3", "0", "3", "6"] if pair_mode else list("012345")
    draw_grid(axes, (left, top, right, bottom), [xy(i/(len(ticks)-1),0)[0] for i in range(len(ticks))], [xy(0,i/4)[1] for i in range(5)], transient=not pair_mode)
    for i, t in enumerate(ticks):
        x, _ = xy(i / (len(ticks) - 1), 0)
        label(axes, x, 138, t, size=7.1)
    for i in range(5):
        _, y = xy(0, i / 4)
        label(axes, left - 13, y, f"{i / 4:g}", size=7.1)
    path(
        axes,
        [(left, top), (right, top), (right, bottom), (left, bottom), (left, top)],
        INK,
        0.96,
        "Plot frame",
    )
    if pair_mode:
        label(
            axes,
            379,
            152,
            [("(V", 0), ("1", 1), (" − V", 0), ("2", 1), (") / (nU", 0), ("T", 1), (")", 0)],
        )
        label(axes, 379, 171, "(b)  Current steering in weak inversion", size=8.5)
        for sign, c, num, t in [(1, BLUE, "1", 0.81), (-1, RED, "2", 0.19)]:
            pts = [xy(i / 200, 1 / (1 + math.exp(-sign * (12 * i / 200 - 6)))) for i in range(201)]
            path(g, pts, c, 1.17, "Normalized branch " + num)
            reserve(axes, *xy(t, 0.81), 21)
            label(g, *xy(t, 0.81), sub("I", num) + sub(" / I", "T"), c)
    else:
        label(axes, 379, 152, "t / τ")
        label(axes, 379, 171, "(b)  Acquisition after switch closure", size=8.5)
        reserve(axes, 303, 34, 34)
        label(g, 303, 34, sub("V", "H") + sub(" / V", "IN"), BLUE)
        path(
            g, [xy(i / 200, 1 - math.exp(-i / 40)) for i in range(201)], BLUE, 1.2, "Step response"
        )
        x, y = xy(math.log(10) / 5, 0.9)
        for a in range(int(y) + 3, bottom - 1, 5):
            line(g, (x, a), (x, a + 2), RED, 0.58, "Time guide")
        circle(g, x, y, 1.7, RED, RED, "90 percent")
        reserve(axes, x + 38, y + 25, 50)
        label(g, x + 38, y + 25, "90% at 2.30τ", RED, 7.5)


def build(kind, folder):
    prs = Presentation()
    prs.slide_width, prs.slide_height = unit(W), unit(H)
    prs.core_properties.author = "FigFET contributors"
    prs.core_properties.last_modified_by = ""
    prs.core_properties.comments = ""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    spec = (pair if kind == "pair" else sampler)(group(slide.shapes, "Circuit"))
    plot(group(slide.shapes, "Analytic response"), kind)
    folder.mkdir(parents=True, exist_ok=True)
    from symbols import finish_deck

    finish_deck(prs).save(folder / (kind + ".pptx"))
    (folder / (kind + ".json")).write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--only", choices=["pair", "sampler"])
    args = parser.parse_args()
    for key in [args.only] if args.only else ["pair", "sampler"]:
        build(key, args.output)
