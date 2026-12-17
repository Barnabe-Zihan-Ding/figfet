"""Render the FigFET workflow. The miniature is the native StrongARM builder.

Development dependencies beyond requirements.txt: resvg-py and Pillow >= 10.
Run python tools/demo.py from a checkout. The installed skill needs neither
the animation nor its optional renderer.
"""

import argparse
from functools import lru_cache
from html import escape
from io import BytesIO
import math
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

from PIL import Image, ImageColor
import resvg_py

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/ic-paper-figures"
sys.path.insert(0, str(SKILL / "scripts"))
from comparator import comparator, comparator_spec  # noqa: E402
from check_wiring import audit  # noqa: E402

W, H = 1440, 690
DEST = ROOT / "docs/media"
BLUE = "#6DA8FF"
MINT = "#5CF2D2"
ICE = "#EBF5FF"
GOLD = "#FFB563"
DURATION = 13.6
FPS = 20


def ramp(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def ease(x):
    return x * x * (3 - 2 * x)


def shine(t, a, b):
    return ease(ramp(t, a - 0.25, a + 0.1)) * (1 - ease(ramp(t, b - 0.1, b + 0.3)))


def path(d, c, w=2, more=""):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {more}/>'


def dot(x, y, r, c=ICE, alpha=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="{alpha}"/>'


def box(x, y, w, h, r, fill, stroke="none", sw=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def txt(x, y, words, size=26, c=ICE, anchor="middle", weight=600, mono=False, tracking=0):
    face = "Menlo,DejaVu Sans Mono,monospace" if mono else "Avenir Next,DejaVu Sans,sans-serif"
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{face}" font-size="{size}" font-weight="{weight}" fill="{c}" letter-spacing="{tracking}">{escape(words)}</text>'


def wrap(d, alpha=1, transform=""):
    return f'<g transform="{transform}" opacity="{alpha:.3f}">{d}</g>'


def halo(x, y, r, c, strength):
    return dot(x, y, r, "url(#" + c + ")", strength)


@lru_cache(maxsize=1)
def latch():
    """Read the actual native groups. Keep labels in the full-size gallery file."""
    spec = comparator_spec()
    if audit(spec):
        raise ValueError("check comparator wiring first")
    slide = comparator().slides[0]
    shapes = {g.name: g.shapes for g in slide.shapes}
    layers = []
    for name in ["Conductors"] + [f"M{i}" for i in range(1, 12)]:
        strokes = []
        for s in shapes[name]:
            if s._element.tag.endswith("cxnSp"):
                a, b = (s.begin_x / 25400, s.begin_y / 25400), (s.end_x / 25400, s.end_y / 25400)
                width = (
                    3.9
                    if s.name == "Supply rail"
                    else 2.8
                    if s.name in ("Channel", "Gate", "Ground")
                    else 1.9
                )
                strokes.append(path(f"M{a[0]:g} {a[1]:g}L{b[0]:g} {b[1]:g}", "#203764", width))
            elif s.name == "Source arrow":
                pts = " ".join(
                    f"{(s.left + int(p.get('x'))) / 25400:.2f},{(s.top + int(p.get('y'))) / 25400:.2f}"
                    for p in s._element.xpath(".//a:pt")
                )
                strokes.append(
                    f'<polygon points="{pts}" fill="#203764" stroke="#203764" stroke-width="1.3"/>'
                )
        layers.append("".join(strokes))
    for x, y in spec["dots"]:
        layers[0] += dot(x, y, 3.2, "#203764")
    for key, (x, y) in spec["pins"].items():
        if key.startswith(("CLK", "IN", "O")):
            col = "#E4751C" if key == "O+" else "#0A5AF5"
            layers[0] += dot(x, y, 4.7, col) + dot(x, y, 2.1, "white")
    return layers


def gradient(name, one, two):
    return f'<linearGradient id="{name}" x2="0.22" y2="1"><stop stop-color="{one}"/><stop offset="1" stop-color="{two}"/></linearGradient>'


def background():
    defs = (
        gradient("sky", "#101B35", "#080F20")
        + gradient("module", "#1A2E50", "#10203B")
        + gradient("sheet", "#FFFFFF", "#DEEAFE")
        + gradient("page", "#214781", "#142A50")
    )
    for name, c in [("blue", "#397DFF"), ("aqua", MINT), ("amber", GOLD), ("core", "#245DE0")]:
        defs += f'<radialGradient id="{name}"><stop stop-color="{c}" stop-opacity=".85"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    defs += '<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="0.9" fill="#38547C" opacity=".54"/></pattern>'
    return (
        "<defs>"
        + defs
        + "</defs>"
        + box(0, 0, W, H, 0, "url(#sky)")
        + halo(740, 279, 480, "core", 0.20)
        + box(0, 0, W, 575, 0, "url(#grid)")
    )


def route(points, rad=18):
    """Subdivide a rounded orthogonal trace so a pulse moves by arc length."""

    def near(p, q, d):
        f = d / math.dist(p, q)
        return tuple(a + (b - a) * f for a, b in zip(p, q))

    out = [points[0]]
    for p, q, r in zip(points, points[1:], points[2:]):
        radius = min(rad, math.dist(p, q) / 2, math.dist(q, r) / 2)
        a, b = near(q, p, radius), near(q, r, radius)
        for j in range(13):
            u = j / 12
            out.append(
                tuple(
                    i * (1 - u) ** 2 + 2 * k * u * (1 - u) + end * u * u
                    for i, k, end in zip(a, q, b)
                )
            )
    out.append(points[-1])
    return out


def poly(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def wire(pts, t, spans, c=BLUE, feedback=False):
    pts = route(pts)
    d = poly(pts)
    total = sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))

    def point(k):
        dist = k * total
        for p, q in zip(pts, pts[1:]):
            step = math.dist(p, q)
            if step and dist <= step:
                return tuple(a + (b - a) * dist / step for a, b in zip(p, q))
            dist -= step
        return pts[-1]

    content = path(
        d, "#896947" if feedback else "#446997", 2.5, 'stroke-dasharray="6 8"' if feedback else ""
    )
    for a, b in spans:
        u = ramp(t, a, b)
        if t < a:
            continue
        opacity = (0.98 if u < 1 else 0.62) * (1 - ramp(t, DURATION - 0.55, DURATION))
        if feedback:
            opacity *= 1 - ramp(t, b, b + 0.48)
        content += wrap(path(d, c, 3, f'stroke-dasharray="{total * u:.1f} 2000"'), opacity)
        if u < 1:
            x, y = point(u)
            haze = "amber" if feedback else "aqua" if c == MINT else "blue"
            content += halo(x, y, 27, haze, 0.98) + dot(x, y, 7, c) + dot(x, y, 3.7, "white")
    x, y = pts[-1]
    if feedback:
        content += path(f"M{x - 6} {y - 9}l6 9 6 -9", GOLD, 3)
    else:
        content += path(f"M{x - 9} {y - 6}l9 6 -9 6", "#87B4F1", 3)
    return content


def brief(t):
    k = shine(t, 0, 1.6)
    art = halo(118, 272, 124, "blue", 0.23 + 0.36 * k)
    art += box(50, 192, 115, 149, 14, "#10284A", "#355786", 2)
    art += '<path d="M81 176H151L188 213V312Q188 327 173 327H81Q66 327 66 312V191Q66 176 81 176Z" fill="url(#page)" stroke="#86B9FA" stroke-width="2.8"/>'
    art += path("M150 178V203Q150 214 161 214H186", "#86B9FA", 2.8)
    art += path("M87 211H124M87 230H161M87 249H142", "#D9EDFF", 4.5)
    art += path("M87 294H102V270H131V294H148V270H165", MINT, 3.5)
    if 0.05 < t < 1.5:
        y = 204 + 95 * ramp(t, 0.05, 1.5)
        art += path(f"M74 {y}H179", MINT, 2.6) + path(f"M74 {y}H179", "#FFFFFF35", 9)
    return (
        wrap(art, 1, "translate(0 27)")
        + txt(119, 443, "Design brief", 28)
        + txt(119, 476, "Circuit + data", 22, "#94AFD0", weight=500)
    )


def module(i, t):
    x, y = 291, 133 + 146 * i
    s = shine(t, [1.73, 1.16, 1.73][i], 3.76 + 0.1 * i)
    art = halo(x + 117, y, 140, "blue", s * 0.42)
    art += box(x, y - 47, 237, 94, 17, "url(#module)", "#36577E", 2)
    art += wrap(box(x, y - 47, 237, 94, 17, "none", BLUE, 2.8), s)
    cx = x + 45
    if i == 0:
        pic = path("M-21 10H-8V-14H20M-8 10H18", "#91BFFF", 3.6)
        for a, b in [(-21, 10), (18, 10), (19, -14)]:
            pic += dot(a, b, 5.6, "#8BC1FF") + dot(a, b, 2.6, "#142640")
    elif i == 1:
        pic = path("M14 -23V-13H-3M14 23V13H-3M-12 0H-23", "#99C7FF", 3.2) + path(
            "M-3 -20V20M-12 -13V13", "#99C7FF", 4.1
        )
        pic += '<path d="M14 13L4 7V19Z" fill="#99C7FF"/>'
    else:
        pic = txt(-6, 11, "A", 39, "#C2DDFF", weight=700) + txt(
            13, 16, "1", 19, "#C2DDFF", weight=700
        )
        pic += path("M-21 23H22", "#76ADFF", 2)
    art += wrap(pic, 1, f"translate({cx} {y})")
    art += txt(x + 85, y + 9, ["Figure type", "Symbols", "Print style"][i], 25, ICE, "start", 600)
    return art


def composition(t):
    k = shine(t, 3.9, 6.5) + shine(t, 8.6, 9.75)
    # Fan out three pages as the agent composes alternatives.
    a = 1 - ease(ramp(t, 4.05, 4.65)) + ease(ramp(t, 5.5, 6.15))
    lift = 6 * k
    art = halo(764, 268, 245, "blue", 0.45 + 0.41 * k)
    for s in [-1, 1]:
        art += wrap(
            box(644, 169, 240, 210, 14, "url(#page)", "#619DF9", 2.1),
            1,
            f"translate({s * 18 * a} 0) rotate({s * 8 * a} 764 270)",
        )
    sheet = box(638, 155, 252, 224, 13, "url(#sheet)", "#B2CEFF", 2)
    # The circuit is always recognizable. During composition the layers
    # light up in symmetric pairs, from the tail to the precharge network.
    order = [0, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 1]
    ink = ""
    for n, body in enumerate(latch()):
        show = 1 - 0.88 * shine(t, 4.15, 4.28 + order[n] * 0.186)
        ink += wrap(body, show)
    sheet += wrap(ink, 1, "translate(639.6 156) scale(.87)")
    if 4.4 < t < 5.87:
        y = 363 - 193 * ease(ramp(t, 4.4, 5.87))
        sheet += path(f"M649 {y}H878", "#457CFF", 2.4)
    if 8.4 < t < 9.89:
        for px, py in [(650, 167), (878, 167), (650, 367), (878, 367)]:
            sheet += box(px - 5, py - 5, 10, 10, 1, "white", "#2553DC", 2.6)
    art += wrap(sheet, 1, f"translate(0 {-lift})")
    art += txt(764, 443, "Compose", 28) + txt(
        764, 476, "Editable layers", 22, "#94AFD0", weight=500
    )
    return art


def review(t):
    cx, cy = 1069, 279
    k = shine(t, 6.46, 7.74) + shine(t, 9.74, 10.72)
    ok = shine(t, 10.19, 13.25)
    warm = shine(t, 7.35, 8.98)
    c = GOLD if warm > 0.5 else MINT if ok > 0.25 else "#89BFFF"
    art = halo(
        cx, cy, 131, "aqua" if ok > 0.25 else "amber" if warm > 0.5 else "blue", 0.18 + 0.32 * k
    )
    art += (
        dot(cx, cy, 78, "#102645")
        + f'<circle cx="{cx}" cy="{cy}" r="78" stroke="#406693" stroke-width="2" fill="none"/>'
    )
    if k > 0.02:
        art += f'<circle cx="{cx}" cy="{cy}" r="82" stroke="{c}" stroke-width="3" fill="none" stroke-linecap="round" stroke-dasharray="72 56.8" transform="rotate({t * 100:.1f} {cx} {cy})" opacity="{k}"/>'
    if ok > 0.25:
        art += path("M1033 279l25 25 48 -54", MINT, 9)
    else:
        art += f'<circle cx="1063" cy="272" r="33" stroke="{c}" stroke-width="5" fill="none"/>'
        art += path("M1088 297L1108 317", c, 8)
        art += path("M1045 281H1060V263H1080", c, 3)
        art += dot(1060, 263, 4.7, c)
    return (
        art
        + txt(cx, 443, "Check", 28)
        + txt(cx, 476, "Nets + print proof", 22, "#94AFD0", weight=500)
    )


def export(i, t):
    y = 133 + i * 146
    k = shine(t, [11.68, 11.07, 11.68][i], 13.25)
    c = [GOLD, "#FF928D", "#85C2FF"][i]
    art = halo(1315, y, 94, "aqua", k * 0.32)
    art += box(1230, y - 44, 170, 88, 16, "url(#module)", "#36577E", 2)
    art += wrap(box(1230, y - 44, 170, 88, 16, "none", MINT, 2.5), k)
    pic = path("M-16 -22H5L16 -11V22H-16Z M5 -22V-11H16", c, 2.7)
    if k > 0.5:
        pic += path("M-8 5L-2 11L9 -2", MINT, 3.5)
    elif i == 2:
        pic += path("M-10 12L-3 3L1 7L6 1L11 11", c, 2.4) + dot(-6, -4, 2, c)
    elif i == 1:
        pic += path("M-9 -1H8M-9 6H8M-9 13H3", c, 2.4)
    else:
        pic += path("M-9 -3H9V10H-9ZM0 11V15", c, 2.4)
    return (
        art
        + wrap(pic, 1, f"translate(1268 {y})")
        + txt(1302, y + 9, ["PPTX", "PDF", "PNG"][i], 26, ICE, "start", 700)
    )


def scene(t):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<title>FigFET drawing workflow</title>",
        background(),
    ]
    for i in range(3):
        y = 133 + 146 * i
        parts.append(
            wire(
                [(188, 279), (241, 279), (241, y), (281, y)]
                if i != 1
                else [(188, 279), (281, 279)],
                t,
                [(0.65, [1.73, 1.16, 1.73][i])],
            )
        )
        parts.append(
            wire(
                [(528, y), (576, y), (576, 279), (614, 279)] if i != 1 else [(528, y), (614, 279)],
                t,
                [([2.87, 3.48, 2.87][i], 4.03)],
            )
        )
        parts.append(
            wire(
                [(1147, 279), (1184, 279), (1184, y), (1220, y)]
                if i != 1
                else [(1147, 279), (1220, 279)],
                t,
                [(10.6, [11.68, 11.07, 11.68][i])],
                MINT,
            )
        )
    parts.append(wire([(887, 279), (981, 279)], t, [(5.88, 6.56), (9.2, 9.95)]))
    parts.append(
        wire([(1069, 200), (1069, 82), (764, 82), (764, 138)], t, [(7.38, 8.72)], GOLD, True)
    )
    parts.append(
        box(860, 58, 119, 47, 22, "#121F3B", "#705A46", 1.5) + txt(919.5, 90, "Refine", 23, GOLD)
    )
    for cx in [241, 576, 1184]:
        parts += [dot(cx, 279, 5.6, "#99BFF6"), dot(cx, 279, 2.7, "#13243F")]
    parts += [brief(t), composition(t), review(t)] + [
        module(i, t) + export(i, t) for i in range(3)
    ]
    parts.append(box(0, 560, 1440, 130, 0, "#0B1529"))
    parts.append(path("M0 560H1440", "#293B58", 2))
    mark = (SKILL / "assets/figfet.svg").read_text()
    parts.append(
        wrap(mark[mark.index("<rect") : mark.index("</svg>")], 1, "translate(47 592) scale(.51)")
    )
    captions = [
        (0, "Read the brief", "Identify the claim and inspect the supplied circuit or data."),
        (1.55, "Choose the view", "Select a figure type, symbols and print dimensions."),
        (3.99, "Build the figure", "Route connections and group each editable element."),
        (6.53, "Check the drawing", "Match the wires to the pin map and inspect the print proof."),
        (7.70, "Refine the layout", "Adjust spacing, then check the revised figure again."),
        (10.57, "Export the files", "Save the editable slide, vector artwork and preview."),
    ]
    step = max(i for i, v in enumerate(captions) if t >= v[0])
    idx = min(step, 3) if step < 5 else 4
    for i, (a, title, sub) in enumerate(captions):
        b = captions[i + 1][0] if i < 5 else DURATION
        if a <= t < b:
            r = ease(ramp(t, a, a + 0.19)) if i > 0 else 1
            op = r * (1 - ease(ramp(t, b - 0.14, b)))
            parts.append(
                wrap(
                    txt(139, 620, title, 32, ICE, "start", 700)
                    + txt(139, 652, sub, 22, "#BACCE6", "start", 500),
                    op,
                    f"translate(0 {(1 - r) * 7})",
                )
            )
    parts.append(txt(1378, 619, f"0{idx + 1} / 05", 23, "#BDD5FF", "end", 600, True))
    for i in range(5):
        x = 1094 + i * 58
        parts.append(
            box(x, 640, 51, 6, 3, MINT if i < idx else "#69A3FF" if i == idx else "#314363")
        )
    parts.append("</svg>")
    return "".join(parts)


def frame(t, width):
    data = resvg_py.svg_to_bytes(svg_string=scene(t), width=width)
    return Image.open(BytesIO(data)).convert("RGB")


def animate(output, width):
    times = [n / FPS for n in range(round(FPS * DURATION))]
    sample = Image.new("RGB", (width, 6 * round(width * H / W)))
    for j, t in enumerate([0, 2.7, 5, 7.5, 10.5, 12]):
        sample.paste(frame(t, width), (0, j * round(width * H / W)))
    # Keep fine strokes and the brief amber feedback pulse in the global palette.
    # Area-weighted quantization alone would spend most entries on the grid.
    custom = []
    for start, end, count in [
        ("#0F203D", MINT, 15),
        ("#152745", GOLD, 16),
        ("#162339", "#FF928D", 6),
        ("#101B35", "#244EA8", 16),
        ("#1240DC", "#407EFF", 6),
        ("#17305A", "#BBD9FF", 10),
        ("#DFEAFE", "#FFFFFF", 6),
        ("#10203B", "#1A2E50", 6),
    ]:
        a, b = ImageColor.getrgb(start), ImageColor.getrgb(end)
        for j in range(count):
            custom.extend(round(u + (v - u) * j / (count - 1)) for u, v in zip(a, b))
    colors = 256 - len(custom) // 3
    pal = sample.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
    pal.putpalette(pal.getpalette()[: colors * 3] + custom)
    frames = [frame(t, width).quantize(palette=pal, dither=Image.Dither.NONE) for t in times]
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=1000 // FPS,
        loop=0,
        optimize=False,
        disposal=1,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=DEST / "workflow.gif")
    cli.add_argument("--width", type=int, default=1280)
    cli.add_argument("--still", type=float, help="render a single PNG at this time in seconds")
    args = cli.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.still is None:
        animate(args.output, args.width)
    else:
        svg = scene(args.still)
        ET.fromstring(svg)
        frame(args.still, args.width).save(args.output.with_suffix(".png"))
