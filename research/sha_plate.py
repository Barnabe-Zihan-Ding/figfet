"""Make one double-column plate from FigFET's public SHA netlist and its 3 pF run.

From the FigFET repository root:
    python research/circuits/run.py build/data
    python research/sha_plate.py build/data build/sha_plate --render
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
from symbols import (
    BLUE,
    RED,
    INK,
    GREY,
    GRID,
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


def schematic(spec):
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
    v["size"] = [504, 365]
    return draw(spec, v)


def stages(g, t, clock):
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
    label(q, 252, 247, "(a)")


def dashed(g, p, q, color=GREY, width=0.5):
    item = line(g, p, q, color, width, "Guide")
    item.line.dash_style = MSO_LINE_DASH_STYLE.DASH


def plot(g, x0, x1, xlim, ylim, xticks, yticks, heading, panel):
    y0, y1 = 270, 339

    def x(t):
        return x0 + (t - xlim[0]) * (x1 - x0) / (xlim[1] - xlim[0])

    def y(v):
        return y1 - (v - ylim[0]) * (y1 - y0) / (ylim[1] - ylim[0])

    label(g, (x0 + x1) / 2, 260, heading)
    for tick in xticks:
        if xlim[0] < tick < xlim[1]:
            dashed(g, (x(tick), y0), (x(tick), y1), GRID, 0.42)
        line(g, (x(tick), y1), (x(tick), y1 + 2), INK, 0.65, "Tick")
        label(g, x(tick), y1 + 7, f"{tick:g}", size=7.1)
    for tick in yticks:
        if ylim[0] < tick < ylim[1]:
            dashed(g, (x0, y(tick)), (x1, y(tick)), GRID, 0.42)
        line(g, (x0 - 2, y(tick)), (x0, y(tick)), INK, 0.65, "Tick")
        label(g, x0 - 11, y(tick), f"{tick:g}".replace("-", "−"), size=7.1)
    path(g, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], INK, 0.76, "Axis frame")
    label(g, (x0 + x1) / 2, 357, "(" + panel + ")   Time (ns)")
    return x, y


def trace(g, t, values, span, x, y, c, name, dash=False):
    points = [(x(s), y(v)) for s, v in zip(t, values) if span[0] - 1e-6 <= s <= span[1] + 1e-6]
    p = path(g, points, c, 1.1 if not dash else 0.94, name)
    if dash:
        p.line.dash_style = MSO_LINE_DASH_STYLE.DASH


def panels(g, t, vin, vout, vh, summary):
    q = group(g, "(b) Full differential transient")
    x, y = plot(
        q,
        25,
        155,
        (0, 600),
        (-0.4, 0.4),
        [0, 150, 300, 450, 600],
        [-0.3, 0, 0.3],
        "Differential voltage (V)",
        "b",
    )
    dashed(q, (x(400), 270), (x(400), 339), GREY, 0.75)
    trace(q, t, vout, (0, 600), x, y, BLUE, "Output")
    trace(q, t, vin, (0, 600), x, y, RED, "Input", True)
    label(q, x(221), y(0.13), "Track")
    label(q, x(525), y(0.13), "Hold")
    label(q, x(157), y(-0.095), sub("V", "O"), BLUE)
    annotate(q, (x(133), y(-0.07)), (x(39), y(-0.02)), "leader", BLUE)
    label(q, x(499), y(-0.12), sub("V", "IN"), RED)
    annotate(q, (x(539), y(-0.15)), (x(560), y(-0.28)), "leader", RED)

    q = group(g, "(c) Track acquisition")
    x, y = plot(
        q,
        195,
        325,
        (0, 120),
        (-0.4, 0.4),
        [0, 30, 60, 90, 120],
        [-0.3, 0, 0.3],
        "Acquisition (V)",
        "c",
    )
    trace(q, t, vout, (0, 120), x, y, BLUE, "Output")
    trace(q, t, vh, (0, 120), x, y, INK, "Held voltage")
    trace(q, t, vin, (0, 120), x, y, RED, "Input", True)
    end = 20 + summary["settling_s"] * 1e9
    for s in [20, end]:
        dashed(q, (x(s), y(-0.35)), (x(s), y(0.24) if s == end else y(-0.29)))
    annotate(q, (x(20), y(-0.25)), (x(end), y(-0.25)), "dimension")
    label(q, x(58), y(-0.15), sub("t", "s") + [(f" = {end - 20:.1f} ns", False)])
    label(q, x(96), y(0.03), "±1 mV", BLUE)
    annotate(q, (x(93), y(0.075)), (x(81), y(0.27)), "leader", BLUE)
    label(q, x(9), y(0.19), sub("V", "H"))
    annotate(q, (x(13), y(0.15)), (x(24), y(0.077)), "leader")
    circle(q, x(end), y(vout[round(end * 2)]), 1.45, WHITE, BLUE, "Settle point")

    q = group(g, "(d) Capture edge")
    x, y = plot(
        q,
        365,
        495,
        (390, 450),
        (-0.2, 1.8),
        [390, 405, 420, 435, 450],
        [0, 0.5, 1, 1.5],
        "Hold error (mV)",
        "d",
    )
    trace(q, t, [(v - 0.3) * 1e3 for v in vout], (390, 450), x, y, BLUE, "Output error")
    trace(q, t, [(v - 0.3) * 1e3 for v in vh], (390, 450), x, y, INK, "Hold node error", True)
    label(q, x(408), y(1.56), sub("V", "H") + [(" − 0.3 V", False)])
    label(q, x(432), y(0.53), sub("V", "O") + [(" − 0.3 V", False)], BLUE)
    annotate(q, (x(422), y(0.59)), (x(414), y(1.1)), "leader", BLUE)
    label(q, x(438), y(1.57), f"{summary['hold_error_at_450ns_v'] * 1000:.3f} mV", BLUE)
    circle(q, x(450), y((vout[900] - 0.3) * 1000), 1.4, WHITE, BLUE, "Readout")


def build(data, out, render=False):
    spec, t, vin, vout, vh, clock, summary = source(data)
    prs, pinmap = schematic(spec)
    slide = prs.slides[0].shapes
    layer = group(slide, "Timing and simulation")
    stages(layer, t, clock)
    panels(layer, t, vin, vout, vh, summary)
    for obj in _leaves(layer):
        for k in ("left", "top", "width", "height"):
            setattr(obj, k, round(getattr(obj, k) / 2))
        for query, field in ((".//a:rPr[@sz]", "sz"), ("./p:spPr/a:ln[@w]", "w")):
            for el in obj._element.xpath(query):
                el.set(field, str(round(int(el.get(field)) / 2)))
    _regroup(slide)
    out.mkdir(exist_ok=True, parents=True)
    f = out / "sha_plate.pptx"
    finish_deck(prs).save(f)
    size, marks = read_page(f)
    _, errors = extract(marks, pinmap)
    errors += issues(inspect(f), native=True, clean=True) + check_geometry(size, marks)[0]
    if errors:
        raise ValueError(errors)
    (out / "sha_plate.json").write_text(
        json.dumps(dict(circuit=pinmap, simulation=summary), indent=2) + "\n"
    )
    print(summary)
    if render:
        from render import render as export

        export(out, ["sha_plate"], width_px=2100, proof_px=1060, check=True)
        proof = print_audit(f, 177.8, pdf=f.with_suffix(".pdf"))
        if proof["errors"] or proof["warnings"]:
            raise ValueError(proof)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--render", action="store_true")
    args = p.parse_args()
    build(args.data, args.out, args.render)
