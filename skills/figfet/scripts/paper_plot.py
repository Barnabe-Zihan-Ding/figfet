"""Editable charts at print scale. Keep computations separate from display geometry."""

import math
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from colors import BLUE, RED, INK, WHITE, ORANGE, GREY
from plot_grid import draw_grid
from symbols import canvas, group, label, line, path, circle, dashed, rgb, unit, shade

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


def quantity_text(value, unit):
    scale, unit = engineering(value, unit)
    return fmt(value / scale, 7) + " " + unit


def frequency_text(value):
    return quantity_text(value, "Hz")


def band_text(metrics):
    a, b = (
        frequency_text(metrics["dominant_" + edge + "_hz"]) for edge in ("low", "high")
    )
    if a == b:
        raise ValueError("use more widely separated band labels")
    return f"{a}–{b}"


def summary(panel, metrics):
    key = panel.highlight
    if key == "dominant_variance_pct":
        return f"{fmt(metrics[key])}% of variance"
    if key == "variance_pct" and "band_1_high_hz" in metrics:
        return f"{fmt(metrics['band_1_variance_pct'])}% at {frequency_text(metrics['band_1_high_hz'])}"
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
        "variance_pct": "Total ",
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


def _text_span(text):
    """Allow for Arial Bold advances at 7.65 pt without a font dependency."""
    widths = {
        " ": 0.28,
        "i": 0.28,
        "l": 0.28,
        ".": 0.28,
        "(": 0.34,
        ")": 0.34,
        "t": 0.34,
        "r": 0.40,
        "f": 0.34,
        "W": 0.95,
        "m": 0.90,
        "M": 0.84,
        "w": 0.79,
    }
    return 3 + 7.65 * sum(
        widths.get(c, 0.58 if c.isdigit() else 0.63 if c.islower() else 0.8)
        for c in text
    )


def _free_slot(frame, width, height, segments):
    """Find a clean legend rectangle, testing whole strokes including steep edges."""
    left, top, right, bottom = frame
    # Clip each segment to a candidate horizontal span, including clearance for
    # markers and guides. Search the complementary vertical intervals.
    for fraction in (1, 0, 0.5, 0.75, 0.25):
        x = left + 3 + (right - left - width - 6) * fraction
        spans = []
        for (a, b), (c, d) in segments:
            if a > c:
                a, b, c, d = c, d, a, b
            if c < x - 3 or a > x + width + 3:
                continue
            if c > a:
                slope = (d - b) / (c - a)
                b, d = (
                    b + slope * max(0, x - 3 - a),
                    d - slope * max(0, c - x - width - 3),
                )
            spans.append((min(b, d) - 3, max(b, d) + 3))
        cursor = top + 3
        gaps = []
        for lo, hi in sorted(spans) + [(bottom - 3, bottom)]:
            if lo - cursor >= height:
                gaps.append((cursor, lo))
            cursor = max(cursor, hi)
        for lo, hi in gaps:
            if lo == top + 3:
                return x, lo
            if hi == bottom - 3:
                return x, hi - height
        if gaps:
            lo, hi = max(gaps, key=lambda gap: gap[1] - gap[0])
            return x, (lo + hi - height) / 2
    return None


def _legend_layout(frame, labels, segments, heading=None):
    """Prefer stacked rows. If dense, grow the y domain for a clear in-frame key."""
    left, top, right, bottom = frame
    paired = len(labels) == 2
    widths = [_text_span(t) + (18 if paired else 0) for t in labels]
    heading_height = 11 if heading else 0
    if heading:
        widths[0] = max(widths[0], _text_span(heading))
    padding = 5
    if max(widths) + 2 * padding > right - left - 6:
        raise ValueError("shorten legend key or use a wider panel")
    layouts = [(max(widths), 13 * len(labels), [0] * len(labels))]
    if paired and sum(widths) + 12 + 2 * padding <= right - left - 6:
        layouts.append((sum(widths) + 12, 13, [0, widths[0] + 12]))
    for width, height, offsets in layouts:
        w, h = width + 2 * padding, height + 4 + heading_height
        origin = _free_slot(frame, w, h, segments)
        if origin:
            break
    extra = 0
    if not origin:
        origin = ((left + right - w) / 2, top + 3)
        extra = h + 7
    x, y = origin
    rows = [
        (x + padding + dx, y + 8.5 + heading_height + (0 if dx else 13 * i), widths[i])
        for i, dx in enumerate(offsets)
    ]
    return (x, y, w, h), rows, extra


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
    top, bottom = y0 + 20, y0 + height - 31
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
    trigger = index == 0 and p.highlight == "trigger_p2p"
    colors = [RED, BLUE] if double else [ORANGE if trigger else BLUE]
    notes = [summary(d, r.metrics) for d, r in zip(data, records)]
    heading = None
    if not double and p.highlight == "dominant_variance_pct":
        heading = band_text(records[0].metrics)
    if double:
        for i, (d, r) in enumerate(zip(data, records)):
            if d.highlight == "dominant_variance_pct":
                notes[i] = f"{fmt(r.metrics[d.highlight])}% in {band_text(r.metrics)}"
        notes = [f"{key}  ({note})" for key, note in zip(keys, notes)]
    # Retain data coordinates until the y range is final. The same simplified
    # paths and guide endpoints drive both clearance testing and native export.
    curves = [simplify([(X(x), y) for x, y in zip(d.x, d.y)]) for d in data]
    guides = []
    markers = []
    if p.kind == "band":
        for value in (-tol, tol):
            guides.append(
                ((left, value), (right, value), GREY if double else RED, 0.65)
            )
    for i, (d, record, col) in enumerate(zip(data, records, colors)):
        if not double and "dominant_variance_pct" in record.metrics:
            for edge in ("low", "high"):
                t = record.metrics[f"dominant_{edge}_hz"]
                if d.x[0] < t < d.x[-1]:
                    markers.append(
                        (X(t), d.y[d.x.index(t)], 1.95, col, "Band boundary")
                    )
        if p.kind == "band" and record.metrics["settling_s"] is not None:
            j = d.x.index(record.metrics["settling_s"])
            px, py = X(d.x[j]), d.y[j]
            guides.append(((px, lo * ys), (px, py), INK, 0.55))
            markers.append((px, py, 2, col, f"Settled {i}"))
        if (
            len(d.x) <= 24
            and p.kind != "step"
            and record.config.get("analysis") != "phase_noise"
        ):
            for j, (px, y) in enumerate(curves[i]):
                markers.append((px, y, 1.65, col, f"sample.{i}.{j}"))
        if not double and p.highlight == "undershoot_v":
            py = min(d.y)
            px = X(d.x[d.y.index(py)])
            guides.append(((px, d.y[0]), (px, py), INK, 0.55))
            markers.append((px, py, 1.9, BLUE, "Minimum"))
        if not double and p.highlight == "average_v":
            py = record.metrics["average_v"]
            guides.append(((left, py), (right, py), INK, 0.55))
        if d.highlight in ("unity_hz", "phase_unity_deg"):
            xx0 = X(record.metrics["unity_hz"])
            py = 0 if d.highlight == "unity_hz" else record.metrics["phase_unity_deg"]
            guides.append(((xx0, lo * ys), (xx0, py), INK, 0.55))
            markers.append((xx0, py, 1.95, col, "Crossover"))
        if not double and p.highlight == "sfdr_db":
            j = d.x.index(record.metrics["spur_hz"])
            markers.append((X(d.x[j]), d.y[j], 2, RED, "Limiting spur"))
    segments = []
    for curve in curves:
        pts = [(x, Y(y)) for x, y in curve]
        segments.extend(zip(pts, pts[1:]))
    segments.extend(((x, Y(y)), (u, Y(v))) for (x, y), (u, v), *_ in guides)
    segments.extend(((x, Y(y)), (x, Y(y))) for x, y, *_ in markers)
    area, rows, extra = _legend_layout(
        (left, top, right, bottom), notes, segments, heading
    )
    if extra:
        hi += (hi - lo) * extra / (bottom - top - extra)
    place(g, "axis", (left + right) / 2, bottom + 22, p.xlabel + " (" + xu + ")", 185)
    dominant = records[0].metrics.get("dominant_variance_pct") if not double else None
    if dominant is not None:
        begin, end = (
            X(records[0].metrics["dominant_" + key + "_hz"]) for key in ("low", "high")
        )
        shade(
            g, begin, top, end - begin, bottom - top, good=True, subtle=True
        ).name = "Largest variance band"
    draw_grid(
        g,
        (left, top, right, bottom),
        [X(t if p.log else t * xs) for t in ticks],
        [Y(level * ys) for level in levels],
        log_x=(u, v) if p.log else None,
        transient=p.xu == "s",
    )
    if dominant is not None:
        for px in (begin, end):
            if left + 1 < px < right - 1:
                dashed(g, (px, top), (px, bottom), ORANGE, 0.85)
    labels = [xt(t) for t in ticks]
    if len(set(labels)) != len(ticks) or any(len(s) > 6 for s in labels):
        raise ValueError("tick ambiguity; use a stated offset or rescale the abscissa")
    for i, t in enumerate(ticks):
        px = X(t if p.log else t * xs)
        place(g, f"x.{i}", px, bottom + 8, xt(t), 30, size=7.1)
    ylabels = [fmt(v, 7) for v in levels]
    if len(set(ylabels)) != len(levels) or any(len(s) > 7 for s in ylabels):
        raise ValueError("use offset data and identify the reference on the ordinate")
    for i, (level, text) in enumerate(zip(levels, ylabels)):
        py = Y(level * ys)
        place(g, f"y.{i}", left - 18, py, text, 27, PP_ALIGN.RIGHT, size=7.1)
    # Interrupt only grid lines. All measured strokes paint above the clear area.
    blank = g.add_shape(MSO_SHAPE.RECTANGLE, *map(unit, area))
    blank.name = "Legend area"
    blank.shadow.inherit = False
    for effect in blank._element.xpath("./p:style/a:effectRef"):
        effect.set("idx", "0")
    blank.fill.solid()
    blank.fill.fore_color.rgb = rgb(WHITE)
    if double:
        blank.line.color.rgb = rgb(INK)
        blank.line.width = unit(0.55)
    else:
        blank.line.fill.background()
    for i, ((x, y, span), text, col) in enumerate(zip(rows, notes, colors)):
        if double:
            mark = line(g, (x, y), (x + 14, y), col, 1.06, f"Legend {i}")
            if not i:
                mark.line.dash_style = MSO_LINE_DASH_STYLE.DASH
            place(
                g,
                f"key.{i}",
                x + 18 + (span - 18) / 2,
                y,
                text,
                span - 18,
                PP_ALIGN.LEFT,
            )
        else:
            if heading:
                place(
                    g,
                    "Band limits",
                    x + span / 2,
                    y - 11,
                    heading,
                    span,
                    PP_ALIGN.CENTER,
                    INK,
                )
            place(g, "metric", x + span / 2, y, text, span, PP_ALIGN.CENTER, col)
    for (x, y), (u0, y1), col, weight in guides:
        dashed(g, (x, Y(y)), (u0, Y(y1)), col, weight)
    path(
        g,
        [(left, top), (right, top), (right, bottom), (left, bottom), (left, top)],
        INK,
        0.96,
        "Frame",
    )
    for i, (curve, col) in enumerate(zip(curves, colors)):
        points = [(x, Y(y)) for x, y in curve]
        if not all(
            left - 0.001 <= px <= right + 0.001 and top - 0.001 <= py <= bottom + 0.001
            for px, py in points
        ):
            raise ValueError("sample outside the plotted area")
        trace = path(g, points, col, 1.06, "trace." + str(i))
        if double and not i:
            trace.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    for x, y, radius, col, role in markers:
        circle(g, x, Y(y), radius, WHITE, col, role)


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
    if records[0].config.get("analysis") == "phase_noise" and len(idx) == 2:
        h += 25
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
