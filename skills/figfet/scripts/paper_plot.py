"""Editable charts at print scale. Keep computations separate from display geometry."""

import math
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.text import PP_ALIGN
from colors import BLUE, RED, INK, GRID, WHITE, ORANGE
from symbols import canvas, group, label, line, path, circle, dashed

WIDTHS = {"single": 252, "double": 504, "transactions": 7.16 * 72}
PREFIX = {
    -15: "f",
    -12: "p",
    -9: "n",
    -6: "µ",
    -3: "m",
    0: "",
    3: "k",
    6: "M",
    9: "G",
    12: "T",
}


def engineering(value, unit):
    if unit not in ("V", "Hz", "A", "W", "s", "Ω", "F") or value == 0:
        return 1, unit
    p = 3 * math.floor(math.log10(abs(value)) / 3 + 1e-12)
    p = max(-15, min(12, p))
    return 10**p, PREFIX[p] + unit


def fmt(v, digits=4):
    return f"{v:.{digits}g}".replace("-", "−")


def summary(panel, metrics):
    key = panel.highlight
    if key == "p2p":
        value = max(panel.y) - min(panel.y)
    else:
        value = metrics[key]
    if value is None:
        return "Unsettled"
    unit = {
        "settling_s": "s",
        "period_s": "s",
        "sfdr_db": "dB",
        "sigma": panel.xu,
        "unity_hz": "Hz",
    }.get(key, panel.yu)
    scale, u = engineering(value, unit)
    prefix = {
        "max": "Max. ",
        "period_s": "Period ",
        "average_v": "Mean ",
        "undershoot_v": "Dip ",
        "hyst_v": "Hysteresis ",
        "peak_pct": "Peak ",
        "loss_w": "Max. ",
        "unity_hz": "Unity at ",
        "phase_first_deg": "Initial ",
        "phase_unity_deg": "At unity ",
        "sigma": "σ = ",
        "settling_s": "Settling ",
        "sfdr_db": "SFDR ",
        "jitter_s": "RMS ",
    }.get(key, "")
    return (
        prefix
        + fmt(value / scale)
        + (" " if u != "°" else "")
        + u
        + (" p–p" if key in ("p2p", "trigger_p2p") else "")
    )


def grid(lo, hi, count=4, pad=True):
    if lo == hi:
        d = abs(lo) * 0.05 or 1
        lo, hi = lo - d, hi + d
    nominal = (hi - lo) / count
    order = 10 ** math.floor(math.log10(nominal))
    step = min((1, 2, 2.5, 5, 10), key=lambda v: abs(v * order - nominal)) * order
    if pad:
        a = math.floor(lo / step + 1e-8)
        b = math.ceil(hi / step - 1e-8)
        lo, hi = min(a * step, lo - 0.12 * step), max(b * step, hi + 0.12 * step)
    else:
        a = math.ceil(lo / step - 1e-8)
        b = math.floor(hi / step + 1e-8)
    return lo, hi, [i * step for i in range(a, b + 1)]


def simplify(pts):
    """Select both extrema and endpoints per sub-point column in original order."""
    if len(pts) < 1600:
        return pts
    from itertools import groupby

    kept = []
    for _, block in groupby(pts, key=lambda q: int(q[0] * 2)):
        row = list(block)
        indices = range(len(row))
        kept.extend(
            row[i]
            for i in sorted(
                {
                    0,
                    len(row) - 1,
                    min(indices, key=lambda i: row[i][1]),
                    max(indices, key=lambda i: row[i][1]),
                }
            )
        )
    return kept


def place(g, ident, x, y, s, width, align=PP_ALIGN.CENTER, c=INK, size=7.65):
    q = label(g, x, y, s, c, size, width)
    q.name = ident
    q.text_frame.paragraphs[0].alignment = align
    return q


def draw_panel(parent, records, index, x0, y0, width, height, letter, keys):
    data = [r.panels[index] for r in records]
    p = data[0]
    double = len(data) > 1
    tag = "panel." + str(index)
    g = group(parent, tag)
    xx = [v for d in data for v in d.x]
    yy = [v for d in data for v in d.y]
    if p.kind == "band":
        tol = records[0].config["tolerance"]
        yy.extend([-tol, tol])
    left, right = x0 + 33, x0 + width - 13
    top, bottom = y0 + (33 if double else 20), y0 + height - 31
    xs, xu = engineering(max(map(abs, xx)), p.xu)
    ys, yu = engineering(max(map(abs, yy)), p.yu)
    # Log ticks use Hz with SI prefixes at the tick, never on both axis and tick.
    if p.log:
        xu = p.xu
        u, v = math.log10(min(xx)), math.log10(max(xx))
        skip = max(1, math.ceil((v - u) / ((right - left) / 24)))
        ticks = [
            10**k for k in range(math.ceil(u - 1e-10), math.floor(v + 1e-10) + 1, skip)
        ]
        if len(ticks) < 2:
            ticks = [min(xx), math.sqrt(min(xx) * max(xx)), max(xx)]

        def xt(t):
            scale, unit = engineering(t, xu)
            return fmt(t / scale, 3) + unit[: -len(xu)]

        def X(t):
            return left + (right - left) * (math.log10(t) - u) / (v - u)
    else:
        u, v, ticks = grid(min(xx) / xs, max(xx) / xs, min(7, int(width / 55)), False)

        def xt(t):
            return fmt(t, 6)

        def X(t):
            return left + (right - left) * (t / xs - u) / (v - u)

    lo, hi, levels = grid(min(yy) / ys, max(yy) / ys)

    def Y(t):
        return bottom - (bottom - top) * (t / ys - lo) / (hi - lo)

    name = letter + p.ylabel + " (" + yu + ")"
    if len(name) > 30 or len(p.xlabel) > 32:
        raise ValueError("shorten the axis title")
    place(g, "quantity", left + 65, top - 11, name, 130, PP_ALIGN.LEFT, size=8.2)
    if double:
        for i, (text, col) in enumerate(zip(keys, (RED, BLUE))):
            start = left + (right - left) / 2 * i
            item = summary(data[i], records[i].metrics)
            if p.highlight in ("unity_hz", "phase_unity_deg"):
                item = item.replace("Unity at ", "").replace("At unity ", "")
            if len(text) + len(item) < 17:
                text += "  (" + item + ")"
            mark = line(
                g, (start, y0 + 8), (start + 14, y0 + 8), col, 1.1, "Legend " + str(i)
            )
            if i == 0:
                mark.line.dash_style = MSO_LINE_DASH_STYLE.DASH
            place(g, "key." + str(i), start + 61, y0 + 8, text, 86, PP_ALIGN.LEFT)
    else:
        metric = summary(p, records[0].metrics)
        if (len(name) * 4.45 + len(metric) * 4.5 + 4) > right - left:
            raise ValueError("shorten label for selected column width")
        ink = (
            ORANGE
            if index == 0
            and len(records[0].panels) > 1
            and records[0].config.get("trigger")
            else BLUE
        )
        place(g, "metric", right - 45, top - 11, metric, 90, PP_ALIGN.RIGHT, ink)
    place(g, "axis", (left + right) / 2, bottom + 22, p.xlabel + " (" + xu + ")", 185)
    labels = [xt(t) for t in ticks]
    if len(set(labels)) != len(ticks) or any(len(s) > 6 for s in labels):
        raise ValueError("tick ambiguity; use a stated offset or rescale the abscissa")
    for i, t in enumerate(ticks):
        px = X(t if p.log else t * xs)
        if left + 0.1 < px < right - 0.1:
            line(g, (px, top), (px, bottom), GRID, 0.38, "Grid")
        place(g, f"x.{i}", px, bottom + 8, xt(t), 30, size=7.1)
    ylabels = [fmt(v, 7) for v in levels]
    if len(set(ylabels)) != len(levels) or any(len(s) > 7 for s in ylabels):
        raise ValueError("use offset data and identify the reference on the ordinate")
    for i, (level, text) in enumerate(zip(levels, ylabels)):
        py = Y(level * ys)
        if top + 0.1 < py < bottom - 0.1:
            line(g, (left, py), (right, py), GRID, 0.38, "Grid")
        place(g, f"y.{i}", left - 18, py, text, 27, PP_ALIGN.RIGHT, size=7.1)
    if p.kind == "band":
        for value in (-tol, tol):
            dashed(g, (left, Y(value)), (right, Y(value)), RED, 0.65)
    path(
        g,
        [(left, top), (right, top), (right, bottom), (left, bottom), (left, top)],
        INK,
        0.75,
        "Frame",
    )
    for i, d in enumerate(data):
        col = RED if double and i == 0 else BLUE
        if (
            not double
            and index == 0
            and len(records[0].panels) > 1
            and records[0].config.get("trigger")
        ):
            col = ORANGE
        points = [(X(x), Y(y)) for x, y in zip(d.x, d.y)]
        if not all(
            left - 0.001 <= px <= right + 0.001 and top - 0.001 <= py <= bottom + 0.001
            for px, py in points
        ):
            raise ValueError("sample outside the plotted area")
        small = simplify(points)
        trace = path(g, small, col, 1.06, "trace." + str(i))
        if double and not i:
            trace.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        if len(points) <= 24 and p.kind != "step":
            for j, (px, py) in enumerate(points):
                circle(g, px, py, 1.65, WHITE, col, f"sample.{i}.{j}")
        if not double and p.highlight == "undershoot_v":
            px, py = points[d.y.index(min(d.y))]
            dashed(g, (px, Y(d.y[0])), (px, py), INK, 0.55)
            circle(g, px, py, 1.9, WHITE, BLUE, "Minimum")
        if not double and p.highlight == "average_v":
            py = Y(records[i].metrics["average_v"])
            dashed(g, (left, py), (right, py), INK, 0.55)
        if d.highlight in ("unity_hz", "phase_unity_deg"):
            xx0 = X(records[i].metrics["unity_hz"])
            py = Y(
                0
                if d.highlight == "unity_hz"
                else records[i].metrics["phase_unity_deg"]
            )
            dashed(g, (xx0, bottom), (xx0, py), INK, 0.55)
            circle(g, xx0, py, 1.95, WHITE, col, "Crossover")
        if (
            not double
            and p.kind == "band"
            and records[i].metrics["settling_s"] is not None
        ):
            xx0 = X(records[i].config["start"] + records[i].metrics["settling_s"])
            dashed(g, (xx0, top), (xx0, bottom), INK, 0.55)
        if not double and p.highlight == "sfdr_db":
            px, py = points[d.x.index(records[i].metrics["spur_hz"])]
            circle(g, px, py, 2, WHITE, RED, "Limiting spur")


def chart(records, width="single", keys=None, only=None):
    w = WIDTHS[width]
    idx = list(range(len(records[0].panels))) if only is None else [only]
    if any(i < 0 or i >= len(r.panels) for r in records for i in idx):
        raise ValueError("missing panel")
    if len(records) > 2 or (
        len(records) == 2
        and (
            not keys
            or len(keys) != 2
            or any(not s.strip() or len(s) > 18 for s in keys)
            or keys[0] == keys[1]
        )
    ):
        raise ValueError("supply two distinct legend keys of at most 18 characters")
    cols = min(2, len(idx)) if w > 300 else 1
    h = (146 if len(idx) > 1 else (166 if w < 300 else 181)) + (
        13 if len(records) > 1 else 0
    )
    prs, root = canvas(h * len(idx) / cols, w)
    for j, i in enumerate(idx):
        letter = f"({chr(97 + j)})  " if len(idx) > 1 else ""
        draw_panel(
            root,
            records,
            i,
            (j % cols) * w / cols,
            (j // cols) * h,
            w / cols,
            h,
            letter,
            keys,
        )
    return prs
