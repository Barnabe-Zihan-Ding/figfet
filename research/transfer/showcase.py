"""Build separate OTA circuit, small-signal and AC figures. Optionally add a review plate."""

# ruff: noqa: E402
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Pt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills/figfet/scripts"))

from colors import BLUE, RED, INK, WHITE, ORANGE, GREY
from evidence import analyze
from netlist import draw, read_netlist
from native_page import read_page
from panels import _leaves, _regroup
from plot_grid import draw_grid
from print_audit import check_geometry, audit as print_audit
from inspect_pptx import inspect, issues as native_issues
from symbols import (
    label,
    line,
    circle,
    path,
    group,
    sub,
    finish_deck,
    annotate,
    canvas,
    rgb,
    stroke,
    unit,
)
from verify_drawing import extract
from replay import evaluate, PIN, require

LOADS = [1, 1.25, 1.5, 1.75, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 9, 10, 11, 12]


def layout(size):
    # Positions and visible pin connections only. Electrical nets come from the SPICE cards.
    return dict(
        size=list(size),
        omit=["VDD", "VINP", "VINN"],
        devices={
            "IP": [21, 155],
            "IN": [80, 66],
            "M13": [21, 36, 1],
            "M14": [21, 83, 1],
            "M12": [80, 165, -1],
            "M3": [133, 36, 1],
            "M4": [313, 36, -1],
            "M5": [133, 80, -1],
            "M6": [313, 80, 1],
            "M1": [188, 77, 1],
            "M2": [258, 77, -1],
            "M11": [223, 111, -1],
            "M7": [133, 139, 1],
            "M8": [313, 139, -1],
            "M9": [133, 175, 1],
            "M10": [313, 175, -1],
            "CL": [365, 154, "v"],
        },
        offsets={
            "IP": [23, -6],
            "IN": [21, -6],
            "CL": [-13, 0],
            "M5": [17, -2],
            "M6": [-17, -2],
            "M1": [-9, 0],
            "M2": [9, 0],
        },
        labels={
            "vdd": "V_DD",
            "bp": "V_BP",
            "bpc": "V_BPC",
            "bn": "V_BN",
            "inp": "V_IN+",
            "inn": "V_IN−",
            "out": "V_OUT",
            "xr": "V_XR",
            "xl": "V_XL",
        },
        rails=[["vdd", 15, 319, 15]],
        ports=[
            ["bp", 54, 57, 0, -10],
            ["bpc", 54, 104, 0, -10],
            ["bn", 101, 138, 0, -10],
            ["bn", 197, 111, 0, 11],
            ["bp", 223, 25, 14, 0],
            ["bpc", 109, 80, 0, 11],
            ["bpc", 337, 80, 0, 11],
            ["inp", 210, 77, 0, -12],
            ["inn", 236, 77, 0, -12],
            ["out", 388, 110, -2, -11],
        ],
        grounds=[[21, 188], [80, 188], [133, 188], [223, 124], [313, 188], [365, 188]],
        tags=[["xl", 154, 47], ["xr", 292, 47]],
        routes=[
            ["M13.S", [21, 15]],
            ["M13.D", "M14.S"],
            ["M13.G", [44, 36], [44, 57]],
            [[21, 57], [54, 57]],
            ["M14.G", [44, 83], [44, 104]],
            [[21, 104], [54, 104]],
            ["M14.D", "IP.P"],
            ["IP.N", [21, 188]],
            [[80, 15], "IN.P"],
            ["IN.N", "M12.D"],
            [[80, 138], [101, 138]],
            ["M12.G", [57, 165], [57, 138], [80, 138]],
            ["M12.S", [80, 188]],
            ["M3.S", [133, 15]],
            ["M4.S", [313, 15]],
            ["M3.G", "M4.G"],
            [[223, 36], [223, 25]],
            ["M3.D", "M5.S"],
            ["M4.D", "M6.S"],
            ["M1.D", [188, 56], [133, 56]],
            ["M2.D", [258, 56], [313, 56]],
            ["M1.G", [210, 77]],
            ["M2.G", [236, 77]],
            ["M1.S", [188, 93], [258, 93], "M2.S"],
            ["M11.D", [223, 93]],
            ["M11.G", [197, 111]],
            ["M11.S", [223, 124]],
            ["M5.G", [109, 80]],
            ["M6.G", [337, 80]],
            ["M5.D", "M7.D"],
            ["M6.D", "M8.D"],
            ["M7.G", "M8.G"],
            [[133, 110], [161, 110], [161, 139]],
            ["M7.S", "M9.D"],
            ["M8.S", "M10.D"],
            ["M9.G", "M10.G"],
            [[133, 157], [161, 157], [161, 175]],
            ["M9.S", [133, 188]],
            ["M10.S", [313, 188]],
            [[313, 110], [388, 110]],
            [[365, 110], "CL.A"],
            ["CL.B", [365, 188]],
        ],
    )


def sweep(folder):
    rows = []
    for pf in LOADS:
        _, results = evaluate((HERE / "folded.cir").read_text(), pf, False)
        rows.append((pf, results["solver_cross_hz"], results["first_order_hz"]))
    with (folder / "sweep.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["load_pf", "unity_hz", "estimate_hz"])
        writer.writerows(rows)


def inputs(folder, sweep_path):
    require(
        hashlib.sha256((HERE / "folded.cir").read_bytes()).hexdigest() == PIN,
        "Unexpected deck",
    )
    curves = []
    for name in ("nominal", "loaded"):
        cfg = json.loads((folder / (name + ".json")).read_text())
        rec = analyze(folder / (name + ".csv"), cfg)
        curves.append(rec)
    with sweep_path.open() as stream:
        reader = csv.DictReader(stream)
        require(
            reader.fieldnames == ["load_pf", "unity_hz", "estimate_hz"],
            "Unexpected sweep units",
        )
        rows = [tuple(map(float, row.values())) for row in reader]
    require([row[0] for row in rows] == LOADS, "Incomplete capacitance sweep")
    reference = json.loads((HERE / "report.json").read_text())["nominal"]["dc"][
        "gm_input_s"
    ]
    for pf, freq, estimate in rows:
        require(
            math.isclose(estimate, reference / (math.tau * pf * 1e-12), rel_tol=1e-5),
            "Bad load estimate",
        )
        require(abs(freq / estimate - 1) < 0.1, "Unexpected crossing")
    require(all(a[1] > b[1] for a, b in zip(rows, rows[1:])), "Nonmonotone crossing")
    for rec, pf in zip(curves, [2, 8]):
        cond = rec.config["conditions"]
        require(
            cond
            == dict(
                load_f=pf * 1e-12,
                positive_source_gate="M1",
                common_mode_v=1.2,
                differential_ac_v=1,
                temperature_c=27,
                supply_v=3.3,
            ),
            "Unmatched AC run",
        )
        require(
            rec.rows == 721 and rec.metrics["unity_crossings"] == 1,
            "Incomplete AC analysis",
        )
        require(
            math.isclose(
                {a: b for a, b, _ in rows}[pf], rec.metrics["unity_hz"], rel_tol=2e-6
            ),
            "Sweep disagrees with AC samples",
        )
    return curves, rows


def decorate(g):
    label(g, 44, 161, "30 µA", size=7.1)
    label(g, 101, 72, "10 µA", size=7.1)
    label(g, 223, 151, "1:1")
    label(g, 223, 186, "1:1")
    for x, sign in [(208, 1), (238, -1)]:
        line(g, (x - 12, 52), (x + 12, 52), GREY, 0.4, "Guide")
        path(
            g,
            [
                (x - 11 + 22 * j / 64, 52 - sign * 4.5 * math.sin(j * math.tau / 64))
                for j in range(65)
            ],
            INK,
            1.05,
            "AC input",
        )
    for x, sign, n in [(133, 1, 1), (313, -1, 2)]:
        # DC current splits between the input and folding branches.
        annotate(g, (x + sign * 8, 63), (x + sign * 42, 63), "current", ORANGE)
        label(g, x + sign * 31, 72, sub("I", str(n)), ORANGE)
        annotate(g, (x + sign * 6, 75), (x + sign * 6, 99), "current", ORANGE)
        label(g, x + sign * 16, 94, sub("I", str(n + 4)), ORANGE)


def equivalent(g, compact=False):
    from symbols import source, route, resistor, ground, cap, dot

    # The first-order output model has its own single-column page. On the optional
    # overview it occupies the narrow right-hand strip with equations underneath.
    a, r, c, out = (411, 446, 477, 494) if compact else (15, 72, 114, 140)
    top, mid, base = (35, 77, 122) if compact else (15, 44, 73)
    source(g, a, mid, controlled=True)
    route(g, [(a, mid - 10), (a, top), (out, top)])
    circle(g, out, top)
    label(g, out - 4, top - 9, sub("v", "o"))
    route(g, [(a, mid + 10), (a, base), (c, base), (c, mid + 2.6)])
    resistor(g, r, mid)
    line(g, (r, top), (r, mid - 13))
    line(g, (r, mid + 13), (r, base + 8))
    for p in ((r, top), (c, top), (r, base)):
        dot(g, *p)
    ground(g, r, base + 8)
    cap(g, c, mid)
    line(g, (c, top), (c, mid - 2.6))
    label(g, c + 13, mid, sub("C", "L"))
    label(g, r + 13, mid, sub("R", "o"))
    label(
        g,
        429 if compact else 44,
        57 if compact else mid,
        sub("−G", "m") + sub("v", "id"),
    )
    x, y = (447, 152) if compact else (201, 44)
    if not compact:
        label(g, x, y - 20, sub("v", "id") + sub(" = v", "IN+") + sub(" − v", "IN−"))
    label(g, x, y, sub("G", "m") + sub(" ≈ g", "m1"))
    label(
        g,
        x,
        y + 20,
        sub("f", "u")
        + sub(" ≈ g", "m1")
        + [(" / (2π", False)]
        + sub("C", "L")
        + [(")", False)],
    )


def clear_grid(g, x, y, w, h, *, legend=False):
    """Reserve the plot key and numeric labels before drawing any data traces."""
    obj = g.add_shape(MSO_SHAPE.RECTANGLE, *map(unit, (x, y, w, h)))
    obj.fill.solid()
    obj.fill.fore_color.rgb = rgb(WHITE)
    stroke(obj, "Legend area" if legend else "Reading area", INK, 0.58)
    if not legend:
        obj.line.fill.background()


def legend(g, x, y, col, text):
    ln = line(g, (x - 8, y), (x + 6, y), col, 1.15, "Key")
    if col == RED:
        ln.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    label(g, x + 20, y, text, col)


def frame(g, x, y, w, h, xticks, yticks, *, log_x=None):
    draw_grid(
        g,
        (x, y, x + w, y + h),
        [x + t * w for t, _ in xticks],
        [y + h * (1 - t) for t, _ in yticks],
        log_x=log_x,
    )
    for t, txt in xticks:
        xx = x + t * w
        line(g, (xx, y + h), (xx, y + h + 2), INK, 0.65, "Tick")
        label(g, xx, y + h + 7, txt, size=7.1)
    for t, txt in yticks:
        yy = y + h * (1 - t)
        line(g, (x - 2, yy), (x, yy), INK, 0.65, "Tick")
        label(g, x - 11, yy, txt, size=7.1)
    path(g, [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], INK, 0.96, "Axes")


def bode(g, x, y, w, h, curves, letter, phase=False):
    lo, hi = (-190, 10) if phase else (-60, 100)

    def X(f):
        return x + w * math.log10(f) / 9

    def Y(v):
        return y + h * (hi - v) / (hi - lo)

    xticks = [
        (k / 9, s)
        for k, s in [(0, "1"), (2, "100"), (4, "10k"), (6, "1M"), (8, "100M")]
    ]
    yticks = [-180, -135, -90, -45, 0] if phase else [-40, 0, 40, 80]
    frame(
        g,
        x,
        y,
        w,
        h,
        xticks,
        [((val - lo) / (hi - lo), str(val).replace("-", "−")) for val in yticks],
        log_x=(0, 9),
    )
    p = 1 if phase else 0
    label(g, x + w / 2, y - 10, "Phase (°)" if phase else "Gain (dB)")
    if not phase:
        line(g, (x, Y(0)), (x + w, Y(0)), GREY, 0.6, "Zero gain")
    series = list(zip(curves, (RED, BLUE)))
    clear_grid(g, x + w - 47, y + 3, 42, 21, legend=True)
    picks = []
    for i, (rec, c) in enumerate(series):
        legend(g, x + w - 36, y + 8.5 + 10 * i, c, ("2 pF", "8 pF")[i])
        f = rec.metrics["unity_hz"]
        val = rec.metrics["phase_unity_deg"] if phase else 0
        xx, yy = X(f), Y(val)
        if phase:
            dx, dy = (-43, -18) if i == 0 else (-39, 18)
            descr = f"{val:.2f}°".replace("-", "−")
        else:
            dx, dy = (3, -0.235 * h) if i == 0 else (-30, 17)
            descr = f"{f / 1e6:.4g} MHz"
        span = 30 if phase else 40
        clear_grid(g, xx + dx - span / 2, yy + dy - 4.5, span, 9)
        picks.append((xx, yy, dx, dy, descr, c))
    for i, (rec, c) in enumerate(series):
        panel = rec.panels[p]
        data = list(zip(panel.x, panel.y))
        require(all(lo <= v <= hi for _, v in data), "Response outside plotted range")
        obj = path(g, [(X(f), Y(v)) for f, v in data], c, 1.15, "AC response")
        if i == 0:
            obj.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    # Both unity markers must remain visible where the phase traces nearly coincide.
    for xx, yy, dx, dy, descr, c in picks:
        circle(g, xx, yy, 2, WHITE, c, "Measurement")
        label(g, xx + dx, yy + dy, descr, c)
        annotate(
            g,
            (xx + dx, yy + dy + (6 if dy < 0 else -6)),
            (xx + (0 if dx > 0 else -2), yy + (-3 if dy < 0 else 3)),
            "leader",
            c,
        )
    label(g, x + w / 2, y + h + 18, "Frequency (Hz)")
    label(g, x + w / 2, y + h + 29, f"({letter})")


def summary_plot(g, x, y, w, h, rows, letter):
    def X(f):
        return x + w * f / 12.5

    def Y(f):
        return y + h * (1 - f / 42e6)

    frame(
        g,
        x,
        y,
        w,
        h,
        [(v / 12.5, str(v)) for v in range(0, 13, 2)],
        [(v / 42, str(v)) for v in range(0, 41, 10)],
    )
    label(g, x + w / 2, y - 10, sub("f", "u") + [(" (MHz)", False)])
    clear_grid(g, x + 63, y + 4, 65, 22, legend=True)
    picks = [
        (X(a), Y(b), f"{a:g} pF", RED if a == 2 else BLUE)
        for a, b, _ in rows
        if a in (2, 8)
    ]
    for xx, yy, _, _ in picks:
        clear_grid(g, xx + 10, yy - 22.5, 20, 9)
    pf_grid = [1 + i / 40 for i in range(441)]
    path(g, [(X(a), Y(rows[0][2] / a)) for a in pf_grid], INK, 1.05, "Dominant pole")
    for a, b, c in rows:
        col = {2: RED, 8: BLUE}.get(a, INK)
        circle(g, X(a), Y(b), 2.15 if col != INK else 1.6, WHITE, col, "Measurement")
    circle(g, x + 72, y + 10, 1.6, WHITE, INK, "Key")
    label(g, x + 102, y + 10, "Simulation")
    line(g, (x + 66, y + 20), (x + 78, y + 20), INK, 1.05, "Key")
    label(
        g,
        x + 102,
        y + 20,
        sub("g", "m1") + [(" / (2π", False)] + sub("C", "L") + [(")", False)],
    )
    for xx, yy, txt, col in picks:
        label(g, xx + 20, yy - 18, txt, col)
        annotate(g, (xx + 15, yy - 12), (xx + 2, yy - 2), "leader", col)
    label(g, x + w / 2, y + h + 18, sub("C", "L") + [(" (pF)", False)])
    label(g, x + w / 2, y + h + 29, f"({letter})")


def figure(folder, name, size, curves, rows):
    overview = name == "folded"
    if name == "folded_circuit" or overview:
        deck, mapping = draw(read_netlist(HERE / "folded.cir"), layout(size))
        slide = deck.slides[0].shapes
    else:
        mapping = None
        deck, slide = canvas(size[1], size[0])
        deck.slide_width, deck.slide_height = map(Pt, size)
    added = group(slide, name.replace("_", " ").title())
    if mapping:
        decorate(group(added, "Bias and folding currents"))
    if name == "folded_model" or overview:
        equivalent(group(added, "First-order output model"), compact=overview)
    if overview:
        label(added, 193, 202, "(a)")
        label(added, 447, 202, "(b)")
    if name == "folded_results" or overview:
        letters, y, h = ("cde", 234, 79) if overview else ("abc", 17, 90)
        for i, title in enumerate(("Gain", "Phase")):
            bode(
                group(added, title),
                23 + 170 * i,
                y,
                141,
                h,
                curves,
                letters[i],
                phase=i == 1,
            )
        summary_plot(
            group(added, "Output load sweep"), 364, y, 135, h, rows, letters[2]
        )
    # Only added layers use 2x editing units. The netlist renderer already uses print points.
    for obj in _leaves(added):
        for k in ("left", "top", "width", "height"):
            setattr(obj, k, round(getattr(obj, k) / 2))
        for pattern, attr in ((".//a:rPr[@sz]", "sz"), ("./p:spPr/a:ln[@w]", "w")):
            for e in obj._element.xpath(pattern):
                e.set(attr, str(round(int(e.get(attr)) / 2)))
    _regroup(slide)
    out = folder / f"{name}.pptx"
    finish_deck(deck).save(out)
    size, marks = read_page(out)
    issues = (
        (extract(marks, mapping)[1] if mapping else [])
        + check_geometry(size, marks)[0]
        + native_issues(inspect(out), native=True, clean=True)
    )
    if issues:
        raise ValueError(issues)
    if name == "folded_circuit":
        (folder / "folded-map.json").write_text(json.dumps(mapping, indent=2) + "\n")


def build(folder, records, sweep_path, overview=False):
    curves, rows = inputs(records, sweep_path)
    pages = {
        "folded_circuit": (401, 198),
        "folded_model": (252, 92),
        "folded_results": (504, 144),
    }
    if overview:
        pages["folded"] = (504, 350)
    for name, size in pages.items():
        figure(folder, name, size, curves, rows)
    return pages


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--records", type=Path, default=HERE)
    parser.add_argument("--sweep", action="store_true")
    parser.add_argument("--render", action="store_true")
    parser.add_argument(
        "--overview", action="store_true", help="Also build the combined review plate"
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.sweep:
        if args.output.resolve() == HERE:
            parser.error("Use a separate directory for the new sweep")
        sweep(args.output)
    pages = build(
        args.output,
        args.records,
        (args.output if args.sweep else HERE) / "sweep.csv",
        args.overview,
    )
    if args.render:
        from render import render

        render(args.output, pages, width_px=2400, proof_px=1060, check=True)
        for name, (width, _) in pages.items():
            proof = print_audit(
                args.output / f"{name}.pptx",
                width * 25.4 / 72,
                pdf=args.output / f"{name}.pdf",
            )
            if proof["errors"] or proof["warnings"]:
                raise ValueError(proof)
