"""Build a schematic and a separate transient figure. Use --only plate for a review sheet.

From the FigFET repository root:
    python research/circuits/run.py build/data
    python research/sha_plate.py build/data build/sha_plate --render

To build just the schematic, no transient records are needed:
    python research/sha_plate.py build/sha_plate --only circuit --render
To build just the three plots:
    python research/sha_plate.py build/data build/sha_plate --only results --render
"""

# ruff: noqa: E402
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if not (ROOT / "skills/figfet/scripts/netlist.py").is_file():
    ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))

from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE
from draw_examples import rgb, unit
from plot_grid import draw_grid
from symbols import (
    BLUE,
    canvas,
    RED,
    INK,
    GREY,
    WHITE,
    annotate,
    label,
    group,
    path,
    sub,
    line,
    circle,
    finish_deck,
)
from panels import _regroup, _leaves
from netlist import read_netlist, draw
from netlist_layout import automatic
from native_page import read_page
from verify_drawing import extract
from inspect_pptx import inspect, issues
from print_audit import check_geometry, audit as print_audit
from evidence import read_table, column, settled


def source(folder):
    spec = read_netlist(ROOT / "research/circuits/sha.cir")
    records = folder / "manifest.json"
    if records.is_file():
        [meta] = [entry for entry in json.loads(records.read_text()) if entry["id"] == "sha_2"]
    else:
        meta = json.loads((folder / "sha_2.json").read_text())
    if (
        meta["source_sha256"] != spec["source_sha256"]
        or meta["id"] != "sha_2"
        or meta["conditions"]["load_f"] != 3e-12
        or meta["conditions"]["hold_f"] != 4e-12
        or meta["target"] != 0.3
        or meta["tolerance"] != 0.001
        or meta["start"] != 2e-8
        or meta["stop"] != 3.95e-7
        or meta["conditions"]["track_end_s"] != 4e-7
        or meta["conditions"]["supply_v"] != 1.8
        or meta["conditions"]["temperature_c"] != 27
        or meta["units"]
        != {"time_s": "s", "vin_v": "V", "vout_v": "V", "vhold_v": "V", "track_v": "V"}
        or meta["points"] != 1201
        or meta["analysis"] != "transient"
        or meta["csv"] != "sha_2.csv"
    ):
        raise ValueError("expected the pinned 3 pF SHA experiment")
    data, digest = read_table(folder / "sha_2.csv", meta["sha256"])
    t, vin, vout, vh, clock = [
        column(data, k) for k in ["time_s", "vin_v", "vout_v", "vhold_v", "track_v"]
    ]
    if len(t) != 1201 or any(abs(s - i * 0.5e-9) > 1e-16 for i, s in enumerate(t)):
        raise ValueError("incorrect transient grid")
    result = settled(t, vout, meta["start"], meta["stop"], meta["target"], meta["tolerance"])
    if result["settling_s"] is None:
        raise ValueError("settling marker requires a resolved crossing")
    result.update(
        hold_error_at_450ns_v=vout[900] - meta["target"],
        hold_error_v=vout[-1] - meta["target"],
        peak_v=max(vout),
        csv_sha256=digest,
        netlist_sha256=meta["source_sha256"],
    )
    return spec, [s * 1e9 for s in t], vin, vout, vh, clock, result


def schematic(spec, height=376):
    v = automatic(spec["instances"])
    v.update(highlight=["outp", "outn"], contrast=["inp", "inm"])
    # Keep device footprints at full size. Use less vertical space in the diode and bias columns.
    rows = {
        91: 81,
        114: 102,
        126: 113,
        133: 122,
        136: 124,
        158: 145,
        182: 167,
        184: 170,
        185: 170,
        202: 187,
        203: 189,
        205: 189,
        218: 202,
        230: 213,
        253: 233,
        268: 246,
    }

    def yy(y):
        return rows.get(y, y)

    for pose in v["devices"].values():
        pose[1] = yy(pose[1])
    for p in v["ports"] + v["tags"]:
        p[2] = yy(p[2])
    for p in v["grounds"]:
        p[1] = yy(p[1])
    for p in v["rails"]:
        p[3] = yy(p[3])
    for route in v["routes"]:
        for p in route:
            if not isinstance(p, str):
                p[1] = yy(p[1])
    v["size"] = [504, height]
    return draw(spec, v)


def stages(g, t, clock, letter):
    q = group(g, "Clock and signal directions")
    # The two ideal drive pulses in the deck are complementary over this window.
    for i in range(2):
        y = 22 + i * 25
        values = [1.8 - a if i else a for a in clock]
        pts = [(236 + x * 46 / 600, y + 5 - 10 * v / 1.8) for x, v in zip(t, values)]
        path(q, pts, INK, 1.05, "Clock")
        label(q, 224, y, sub("Φ", "H" if i else "T"))
    dashed(q, (236 + 46 * 400 / 600, 11), (236 + 46 * 400 / 600, 58))
    for x, s in [(21, 1), (483, -1)]:
        annotate(q, (x + s * 9, 46), (x + s * 49, 46), "signal", RED)
        pts = [
            (x + s * 24, 21 + 5),
            (x + s * 35, 21 + 5),
            (x + s * 36, 21 - 5),
            (x + s * 49, 21 - 5),
        ]
        path(q, pts, RED, 1.05, "Input edge")
        annotate(q, (x + s * 90, 27), (x + s * 124, 27), "signal", INK)
    label(q, 280, 132, "10 µA", size=7.1)
    if letter:
        label(q, 252, 247, "(a)")


def dashed(g, p, q, color=GREY, width=0.5):
    item = line(g, p, q, color, width, "Guide")
    item.line.dash_style = MSO_LINE_DASH_STYLE.DASH


def plot(g, x0, x1, xlim, ylim, xticks, yticks, heading, panel):
    y0, y1 = 17, 86

    def x(t):
        return x0 + (t - xlim[0]) * (x1 - x0) / (xlim[1] - xlim[0])

    def y(v):
        return y1 - (v - ylim[0]) * (y1 - y0) / (ylim[1] - ylim[0])

    label(g, (x0 + x1) / 2, 7, heading)
    draw_grid(g, (x0, y0, x1, y1), [x(t) for t in xticks], [y(t) for t in yticks], transient=True)
    for tick in xticks:
        line(g, (x(tick), y1), (x(tick), y1 + 2), INK, 0.65, "Tick")
        label(g, x(tick), y1 + 7, f"{tick:g}", size=7.1)
    for tick in yticks:
        line(g, (x0 - 2, y(tick)), (x0, y(tick)), INK, 0.65, "Tick")
        label(g, x0 - 11, y(tick), f"{tick:g}".replace("-", "−"), size=7.1)
    path(g, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], INK, 0.96, "Axis frame")
    label(g, (x0 + x1) / 2, 104, "Time (ns)")
    label(g, (x0 + x1) / 2, 115, f"({panel})")
    return x, y


def trace(g, t, values, span, x, y, c, name, dash=False):
    points = [(x(s), y(v)) for s, v in zip(t, values) if span[0] - 1e-6 <= s <= span[1] + 1e-6]
    p = path(g, points, c, 1.1 if not dash else 0.94, name)
    if dash:
        p.line.dash_style = MSO_LINE_DASH_STYLE.DASH


def clear_grid(g, cx, cy, width, height, name="Readout area"):
    """Mask only the grid. All waveform strokes are drawn above this rectangle."""
    box = (cx - width / 2, cy - height / 2, width, height)
    obj = g.add_shape(MSO_SHAPE.RECTANGLE, *map(unit, box))
    obj.name = name
    obj.shadow.inherit = False
    for effect in obj._element.xpath("./p:style/a:effectRef"):
        effect.set("idx", "0")
    obj.fill.solid()
    obj.fill.fore_color.rgb = rgb(WHITE)
    obj.line.fill.background()


def key(g, x, y, content, color, dashed_line=False, offset=23):
    item = line(g, (x, y), (x + 13, y), color, 0.94 if dashed_line else 1.1, "Legend sample")
    if dashed_line:
        item.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    label(g, x + offset, y, content, color)


def panels(g, t, vin, vout, vh, summary, letters):
    q = group(g, f"({letters[0]}) Full differential transient")
    x, y = plot(
        q,
        25,
        155,
        (0, 600),
        (-0.4, 0.4),
        [0, 150, 300, 450, 600],
        [-0.3, 0, 0.3],
        "Differential voltage (V)",
        letters[0],
    )
    clear_grid(q, x(221), y(0.13), 24, 10)
    clear_grid(q, x(525), y(0.13), 21, 10)
    clear_grid(q, x(138) + 14.5, y(-0.162), 35, 23, "Legend area")
    dashed(q, (x(400), y(0.4)), (x(400), y(-0.4)), INK, 0.75)
    trace(q, t, vout, (0, 600), x, y, BLUE, "Output")
    trace(q, t, vin, (0, 600), x, y, RED, "Input", True)
    label(q, x(221), y(0.13), "Track")
    label(q, x(525), y(0.13), "Hold")
    key(q, x(138), y(-0.092), sub("V", "IN"), RED, True)
    key(q, x(138), y(-0.232), sub("V", "O"), BLUE)

    q = group(g, f"({letters[1]}) Track acquisition")
    x, y = plot(
        q,
        195,
        325,
        (0, 120),
        (-0.4, 0.4),
        [0, 30, 60, 90, 120],
        [-0.3, 0, 0.3],
        "Differential voltage (V)",
        letters[1],
    )
    clear_grid(q, x(58), y(-0.21), 44, 10)
    clear_grid(q, x(64), y(0.055), 26, 10)
    clear_grid(q, x(87) + 14.5, y(0.006), 35, 37, "Legend area")
    trace(q, t, vout, (0, 120), x, y, BLUE, "Output")
    trace(q, t, vh, (0, 120), x, y, INK, "Held voltage")
    trace(q, t, vin, (0, 120), x, y, RED, "Input", True)
    end = 20 + summary["settling_s"] * 1e9
    for s in [20, end]:
        dashed(q, (x(s), y(-0.35)), (x(s), y(0.24) if s == end else y(-0.29)))
    annotate(q, (x(20), y(-0.35)), (x(end), y(-0.35)), "dimension")
    label(q, x(58), y(-0.21), sub("t", "s") + [(f" = {end - 20:.1f} ns", False)])
    label(q, x(64), y(0.055), "±1 mV", BLUE)
    annotate(q, (x(68), y(0.115)), (x(79), y(0.27)), "leader", BLUE)
    key(q, x(87), y(0.155), sub("V", "IN"), RED, True)
    key(q, x(87), y(0.006), sub("V", "H"), INK)
    key(q, x(87), y(-0.143), sub("V", "O"), BLUE)
    circle(q, x(end), y(vout[round(end * 2)]), 1.45, WHITE, BLUE, "Settle point")

    q = group(g, f"({letters[2]}) Capture edge")
    x, y = plot(
        q,
        365,
        495,
        (390, 450),
        (-0.2, 1.8),
        [390, 405, 420, 435, 450],
        [0, 0.5, 1, 1.5],
        "Hold error (mV)",
        letters[2],
    )
    clear_grid(q, x(419) + 27, y(0.44), 60, 24, "Legend area")
    clear_grid(q, x(432), y(1.61), 40, 10)
    trace(q, t, [(v - 0.3) * 1e3 for v in vout], (390, 450), x, y, BLUE, "Output error")
    trace(q, t, [(v - 0.3) * 1e3 for v in vh], (390, 450), x, y, INK, "Hold node error", True)
    key(q, x(419), y(0.63), sub("V", "H") + [(" − 0.3 V", False)], INK, True, 37)
    key(q, x(419), y(0.25), sub("V", "O") + [(" − 0.3 V", False)], BLUE, False, 37)
    label(q, x(432), y(1.61), f"{summary['hold_error_at_450ns_v'] * 1000:.3f} mV", BLUE)
    annotate(q, (x(442), y(1.57)), (x(449), y(1.327)), "leader", BLUE)
    circle(q, x(450), y((vout[900] - 0.3) * 1000), 1.4, WHITE, BLUE, "Readout")


def place(layer, top=0):
    """Convert newly drawn 2x editing primitives to actual print points."""
    for obj in _leaves(layer):
        for k in ("left", "top", "width", "height"):
            setattr(obj, k, round(getattr(obj, k) / 2))
        obj.top += Pt(top)
        for query, field in ((".//a:rPr[@sz]", "sz"), ("./p:spPr/a:ln[@w]", "w")):
            for el in obj._element.xpath(query):
                el.set(field, str(round(int(el.get(field)) / 2)))


def write(prs, out, kind, pinmap, summary):
    _regroup(prs.slides[0].shapes)
    f = out / f"sha_{kind}.pptx"
    finish_deck(prs).save(f)
    size, marks = read_page(f)
    errors = issues(inspect(f), native=True, clean=True) + check_geometry(size, marks)[0]
    if size[0] != 504:
        errors.append("expected a 504 pt double-column page")
    info = {}
    if pinmap is not None:
        errors.extend(extract(marks, pinmap)[1])
        info["circuit"] = pinmap
    if summary is not None:
        info["simulation"] = summary
    if errors:
        raise ValueError(errors)
    f.with_suffix(".json").write_text(json.dumps(info, indent=2) + "\n")
    return f


def build(data, out, render=False, only=None):
    if only == "circuit":
        # Draw the first transition of the ideal complementary drives from the pinned deck.
        spec = read_netlist(ROOT / "research/circuits/sha.cir")
        cards = {v["card"] for v in spec["instances"].values()}
        if (
            not {
                "vtrack track 0 pulse(1.8 0 400n 1n 1n 650n 1250n)",
                "vhold hold 0 pulse(0 1.8 400n 1n 1n 650n 1250n)",
            }
            <= cards
        ):
            raise ValueError("review the clock schedules against the new deck")
        t = [index * 0.5 for index in range(1201)]
        clock = [1.8 * max(0.0, min(1.0, 401 - time)) for time in t]
    else:
        if data is None:
            raise ValueError("supply a directory with simulation records")
        spec, t, vin, vout, vh, clock, summary = source(data)
        print(summary)
    out.mkdir(exist_ok=True, parents=True)
    decks = []
    for kind in [only] if only else ("circuit", "results"):
        combined = kind == "plate"
        if kind == "results":
            prs, slide = canvas(123)
            prs.slide_width, prs.slide_height = Pt(504), Pt(123)
            pinmap = None
        else:
            prs, pinmap = schematic(spec, 376 if combined else 251)
            slide = prs.slides[0].shapes
            layer = group(slide, "Drive signals")
            stages(layer, t, clock, combined)
            place(layer)
        if kind != "circuit":
            layer = group(slide, "Transient simulation")
            panels(layer, t, vin, vout, vh, summary, "bcd" if combined else "abc")
            place(layer, 253 if combined else 0)
        decks.append(write(prs, out, kind, pinmap, summary if kind != "circuit" else None))
    if render:
        from render import render as export

        export(out, [f.stem for f in decks], width_px=2100, proof_px=1060, check=True)
        for f in decks:
            proof = print_audit(f, 177.8, pdf=f.with_suffix(".pdf"))
            if proof["errors"] or proof["warnings"]:
                raise ValueError(proof)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path, nargs="?")
    p.add_argument("out", type=Path)
    p.add_argument("--render", action="store_true")
    p.add_argument("--only", choices=("circuit", "results", "plate"))
    args = p.parse_args()
    if args.data is None and args.only != "circuit":
        p.error("a simulation data directory is required unless using --only circuit")
    build(args.data, args.out, args.render, args.only)
