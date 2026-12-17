"""Build the folded-cascode plate from the public netlist, two AC records and a load sweep."""

# ruff: noqa: E402
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys
from pptx.enum.dml import MSO_LINE_DASH_STYLE

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills/figfet/scripts"))

from colors import BLUE, RED, GRID, INK, WHITE, ORANGE, GREY
from evidence import analyze
from netlist import draw, read_netlist
from native_page import read_page
from panels import _leaves, _regroup
from print_audit import check_geometry, audit as print_audit
from inspect_pptx import inspect, issues as native_issues
from symbols import label, line, circle, path, group, sub, finish_deck, annotate
from verify_drawing import extract
from replay import evaluate, PIN, require

LOADS = [1, 1.25, 1.5, 1.75, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 9, 10, 11, 12]


def layout():
    # Positions and visible pin connections only. Electrical nets come from the SPICE cards.
    return dict(
        size=[504, 201],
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
            "CL": [358, 154, "v"],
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
        grounds=[[21, 188], [80, 188], [133, 188], [223, 124], [313, 188], [358, 188]],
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
            [[358, 110], "CL.A"],
            ["CL.B", [358, 188]],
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
        hashlib.sha256((HERE / "folded.cir").read_bytes()).hexdigest() == PIN, "Unexpected deck"
    )
    curves = []
    for name in ("nominal", "loaded"):
        cfg = json.loads((folder / (name + ".json")).read_text())
        rec = analyze(folder / (name + ".csv"), cfg)
        curves.append(rec)
    with sweep_path.open() as stream:
        reader = csv.DictReader(stream)
        require(
            reader.fieldnames == ["load_pf", "unity_hz", "estimate_hz"], "Unexpected sweep units"
        )
        rows = [tuple(map(float, row.values())) for row in reader]
    require([row[0] for row in rows] == LOADS, "Incomplete capacitance sweep")
    reference = json.loads((HERE / "report.json").read_text())["nominal"]["dc"]["gm_input_s"]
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
        require(rec.rows == 721 and rec.metrics["unity_crossings"] == 1, "Incomplete AC analysis")
        require(
            math.isclose({a: b for a, b, _ in rows}[pf], rec.metrics["unity_hz"], rel_tol=2e-6),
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
    label(g, 193, 202, "(a)")
    for i, (c, v) in enumerate([(RED, "2 pF"), (BLUE, "8 pF")]):
        legend(g, 369, 144 + 17 * i, c, v)


def equivalent(g):
    from symbols import source, route, resistor, ground, cap, dot

    source(g, 411, 77, controlled=True)
    route(g, [(411, 67), (411, 35), (494, 35)])
    circle(g, 494, 35)
    label(g, 490, 24, sub("v", "o"))
    route(g, [(411, 87), (411, 122), (477, 122), (477, 79.6)])
    resistor(g, 446, 77)
    route(g, [(446, 35), (446, 64)])
    route(g, [(446, 90), (446, 130)])
    for p in ((446, 35), (477, 35), (446, 122)):
        dot(g, *p)
    ground(g, 446, 130)
    cap(g, 477, 77)
    line(g, (477, 35), (477, 74.4))
    label(g, 489, 77, sub("C", "L"))
    label(g, 459, 77, sub("R", "o"))
    label(g, 429, 57, sub("−G", "m") + sub("v", "id"))
    label(g, 447, 152, sub("G", "m") + sub(" ≈ g", "m1"))
    label(
        g,
        447,
        173,
        sub("f", "u") + sub(" ≈ g", "m1") + [(" / (2π", False)] + sub("C", "L") + [(")", False)],
    )
    label(g, 447, 202, "(b)")


def legend(g, x, y, col, text):
    ln = line(g, (x - 4, y), (x + 6, y), col, 1.15, "Key")
    if col == RED:
        ln.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    label(g, x + 18, y, text, col)


def frame(g, x, y, w, h, xticks, yticks):
    for t, txt in xticks:
        if 0 < t < 1:
            line(g, (x + t * w, y), (x + t * w, y + h), GRID, 0.38, "Grid")
        label(g, x + t * w, y + h + 8, txt, size=7.1)
    for t, txt in yticks:
        if 0 < t < 1:
            line(g, (x, y + h * (1 - t)), (x + w, y + h * (1 - t)), GRID, 0.38, "Grid")
        label(g, x - 11, y + h * (1 - t), txt, size=7.1)
    path(g, [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], INK, 0.78, "Axes")


def bode(g, x, y, w, h, curves, phase=False):
    lo, hi = (-190, 10) if phase else (-60, 100)

    def X(f):
        return x + w * math.log10(f) / 9

    def Y(v):
        return y + h * (hi - v) / (hi - lo)

    xticks = [(k / 9, s) for k, s in [(0, "1"), (2, "100"), (4, "10k"), (6, "1M"), (8, "100M")]]
    yticks = [-180, -135, -90, -45, 0] if phase else [-40, 0, 40, 80]
    frame(
        g,
        x,
        y,
        w,
        h,
        xticks,
        [((val - lo) / (hi - lo), str(val).replace("-", "−")) for val in yticks],
    )
    p = 1 if phase else 0
    label(g, x + 19, y - 11, "Phase (°)" if phase else "Gain (dB)", size=8.3)
    if not phase:
        line(g, (x, Y(0)), (x + w, Y(0)), GREY, 0.6, "Zero gain")
    for i, (rec, c) in enumerate(zip(curves, (RED, BLUE))):
        legend(g, x + 65 + 45 * i, y - 11, c, ("2 pF", "8 pF")[i])
        panel = rec.panels[p]
        data = list(zip(panel.x, panel.y))
        require(all(lo <= v <= hi for _, v in data), "Response outside plotted range")
        obj = path(g, [(X(f), Y(v)) for f, v in data], c, 1.15, "AC response")
        if i == 0:
            obj.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        f = rec.metrics["unity_hz"]
        val = rec.metrics["phase_unity_deg"] if phase else 0
        xx, yy = X(f), Y(val)
        circle(g, xx, yy, 2, WHITE, c, "Measurement")
        if phase:
            dx, dy = (-23, -22) if i == 0 else (-39, 21)
            descr = f"{val:.2f}°".replace("-", "−")
        else:
            dx, dy = (-14, -30) if i == 0 else (-30, 17)
            descr = f"{f / 1e6:.4g} MHz"
        label(g, xx + dx, yy + dy, descr, c)
        annotate(
            g,
            (xx + dx, yy + dy + (6 if dy < 0 else -6)),
            (xx - 2, yy + (-3 if dy < 0 else 3)),
            "leader",
            c,
        )
    label(g, x + w / 2, y + h + 20, ("(d)" if phase else "(c)") + "   Frequency (Hz)")


def summary_plot(g, x, y, w, h, rows):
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
    label(g, x + 18, y - 11, sub("f", "u") + [(" (MHz)", False)])
    pf_grid = [1 + i / 40 for i in range(441)]
    path(g, [(X(a), Y(rows[0][2] / a)) for a in pf_grid], INK, 1.05, "Dominant pole")
    for a, b, c in rows:
        col = {2: RED, 8: BLUE}.get(a, INK)
        circle(g, X(a), Y(b), 2.15 if col != INK else 1.6, WHITE, col, "Measurement")
    circle(g, x + 68, y + 12, 1.6, WHITE, INK, "Key")
    label(g, x + 98, y + 12, "Simulation")
    line(g, (x + 62, y + 25), (x + 74, y + 25), INK, 1.05, "Key")
    label(g, x + 98, y + 25, sub("g", "m1") + [(" / (2π", False)] + sub("C", "L") + [(")", False)])
    for pf, txt, col in [(2, "2 pF", RED), (8, "8 pF", BLUE)]:
        xx, yy = X(pf), Y(dict((a, b) for a, b, _ in rows)[pf])
        label(g, xx + 20, yy - 18, txt, col)
        annotate(g, (xx + 15, yy - 12), (xx + 2, yy - 2), "leader", col)
    label(g, x + w / 2, y + h + 20, [("(e)   ", False)] + sub("C", "L") + [(" (pF)", False)])


def build(folder, records, sweep_path):
    curves, rows = inputs(records, sweep_path)
    deck, mapping = draw(read_netlist(HERE / "folded.cir"), layout())
    slide = deck.slides[0].shapes
    added = group(slide, "Signal flow and transfer")
    decorate(group(added, "Bias, folding currents and load"))
    equivalent(group(added, "First-order output model"))
    for i in (0, 1):
        bode(group(added, ("Gain", "Phase")[i]), 23 + 170 * i, 234, 141, 79, curves, i)
    summary_plot(group(added, "Output load sweep"), 364, 234, 135, 79, rows)
    for obj in _leaves(added):
        for k in ("left", "top", "width", "height"):
            setattr(obj, k, round(getattr(obj, k) / 2))
        for pattern, attr in ((".//a:rPr[@sz]", "sz"), ("./p:spPr/a:ln[@w]", "w")):
            for e in obj._element.xpath(pattern):
                e.set(attr, str(round(int(e.get(attr)) / 2)))
    _regroup(slide)
    deck.slide_height = 342 * 12700
    out = folder / "folded.pptx"
    finish_deck(deck).save(out)
    size, marks = read_page(out)
    issues = (
        extract(marks, mapping)[1]
        + check_geometry(size, marks)[0]
        + native_issues(inspect(out), native=True, clean=True)
    )
    if issues:
        raise ValueError(issues)
    (folder / "folded-map.json").write_text(json.dumps(mapping, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--records", type=Path, default=HERE)
    parser.add_argument("--sweep", action="store_true")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.sweep:
        if args.output.resolve() == HERE:
            parser.error("Use a separate directory for the new sweep")
        sweep(args.output)
    build(args.output, args.records, (args.output if args.sweep else HERE) / "sweep.csv")
    if args.render:
        from render import render

        render(args.output, ["folded"], width_px=2400, proof_px=1060, check=True)
        proof = print_audit(args.output / "folded.pptx", 177.8, pdf=args.output / "folded.pdf")
        if proof["errors"] or proof["warnings"]:
            raise ValueError(proof)
