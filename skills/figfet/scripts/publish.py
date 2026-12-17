"""Plan from CSV/TSV files or build a traceable figure in a fresh directory."""

import argparse
import csv
import math
import json
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from artwork_text import require_english
from evidence import analyze, digest, paired, read_table, suggest
from native_page import read_page
from paper_plot import band_text, chart, frequency_text, quantity_text, summary, WIDTHS


def dump(path, obj):
    path.write_text(
        json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def record(path):
    path = Path(path)
    cfg = json.loads(path.read_text(encoding="utf-8"))
    return analyze(path.parent / cfg["csv"], cfg)


def caption(r, panels):
    c = r.config
    items = [
        p.ylabel if p.ylabel.split()[0].isupper() else p.ylabel.lower() for p in panels
    ]
    text = c["source"].strip()
    s = " and ".join(items) + " (" + text + ")."
    s = s[0].upper() + s[1:]
    if c["analysis"] == "spectrum":
        s += f" One coherent {r.rows}-point record with a rectangular window and DC excluded. Noise {c['noise']}. The display floor is −300 dBc."
    if c["analysis"] == "phase_noise" and len(r.panels) > 1:
        x = r.panels[0].x
        s += f" The continuous SSB spectrum was integrated from {frequency_text(x[0])} to {frequency_text(x[-1])}"
        if "jitter_s" in r.metrics:
            s += f" at a carrier frequency of {frequency_text(c['carrier_hz'])}"
        s += "."
        if "dominant_variance_pct" in r.metrics:
            s += f" The {band_text(r.metrics)} band accounts for {summary(r.panels[0], r.metrics)}."
    if "settling_s" in r.metrics and panels[-1].kind == "band":
        tol, target = (quantity_text(c[k], "V") for k in ("tolerance", "target"))
        start, stop = (quantity_text(c[k], "s") for k in ("start", "stop"))
        s += f" Elapsed time starts at {start}. Settling requires the sampled output to remain within ±{tol} of {target} through the readout at {stop}."
    if c.get("event") == "undershoot" and panels[-1].highlight == "undershoot_v":
        s += " The dip is relative to the initial sample."
    if panels[-1].highlight in ("period_s", "hyst_v"):
        s += f" The crossing threshold is {c['threshold']:g} V."
    if c["analysis"] == "statistics":
        s += f" The sample standard deviation uses {r.rows} observations."
    require_english(s)
    return s


def comparison(records, factor, keys=None):
    if len(records) == 2:
        paired(*(r.config for r in records), factor)
        if records[0].digest == records[1].digest:
            raise ValueError(
                "identical data bytes; confirm the second run independently"
            )
        primary = [next(p for p in r.panels if p.kind != "band") for r in records]
        if records[0].config["analysis"] not in ("statistics",) and not all(
            math.isclose(primary[0].x[j], primary[1].x[j], rel_tol=1e-10, abs_tol=1e-18)
            for j in (0, -1)
        ):
            raise ValueError(
                "different observation ranges; specify matched records or separate panels"
            )
        if len(records[0].panels) != len(records[1].panels):
            raise ValueError("comparison panels differ")
        for a, b in zip(records[0].panels, records[1].panels):
            if (a.xu, a.yu, a.ylabel, a.kind) != (b.xu, b.yu, b.ylabel, b.kind):
                raise ValueError("panel definitions differ")
        if (
            records[0].config["analysis"] == "spectrum"
            and records[0].rows != records[1].rows
        ):
            raise ValueError("use matching FFT lengths")
    elif factor or keys:
        raise ValueError("a comparison needs two complete records")


def aligned_settling(records):
    """Give both error curves the same zoom, preserving the unabridged inputs."""
    if len(records) != 2 or records[0].panels[-1].kind != "band":
        return records
    first = min(r.panels[-1].x[0] for r in records)
    aligned = []
    for r in records:
        c = r.config
        full, band = r.panels
        pairs = [
            (t - c["start"], v - c["target"])
            for t, v in zip(full.x, full.y)
            if first <= t - c["start"] and t <= c["stop"]
        ]
        detail = replace(band, x=[t for t, _ in pairs], y=[v for _, v in pairs])
        aligned.append(replace(r, panels=[full, detail]))
    return aligned


def build(
    records, out, *, width="single", factor=None, keys=None, only=None, render=False
):
    comparison(records, factor, keys)
    records = aligned_settling(records)
    out = Path(out).resolve()
    if out.exists():
        raise FileExistsError("choose a fresh output directory")
    prs = chart(records, width, keys, only)
    settings = dict(
        width=width,
        width_mm=WIDTHS[width] * 25.4 / 72,
        factor=factor,
        keys=keys,
        only=only,
    )
    selected = range(len(records[0].panels)) if only is None else [only]
    out.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        folder = Path(tmp) / "result"
        folder.mkdir()
        deck = folder / "figure.pptx"
        prs.save(deck)
        size, marks = read_page(deck, settings["width_mm"])
        data = []
        captions = []
        with (folder / "metrics.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["run", "source_sha256", "metric", "value", "unit"])
            for j, r in enumerate(records):
                shown = [r.panels[i] for i in selected]
                bindings = [
                    dict(
                        id=f"panel.{i}",
                        x=p.xlabel,
                        y=p.ylabel,
                        metric=p.highlight,
                        text=summary(p, r.metrics),
                        domain=[min(p.x), max(p.x)],
                    )
                    for i, p in zip(selected, shown)
                ]
                if len(records) == 1:
                    actual = {m.groups[-1]: m.text for m in marks if m.name == "metric"}
                    if actual != {row["id"]: row["text"] for row in bindings}:
                        raise ValueError(
                            "missing or incorrect metric label after export"
                        )
                data.append(
                    dict(
                        source_sha256=r.digest,
                        rows=r.rows,
                        definition=r.config,
                        metrics=r.metrics,
                        views=bindings,
                        withheld=r.withheld,
                    )
                )
                name = keys[j] if keys else "A"
                details = ". ".join(
                    v["text"]
                    for v in bindings
                    if v["metric"] != "dominant_variance_pct"
                )
                captions.append(
                    (name + ". " if keys else "")
                    + caption(r, shown)
                    + (" " + details + "." if details else "")
                )
                for key, value in r.metrics.items():
                    unit = {
                        "s": "s",
                        "v": "V",
                        "w": "W",
                        "db": "dB",
                        "hz": "Hz",
                        "pct": "%",
                        "deg": "deg",
                    }.get(
                        key.split("_")[-1],
                        "1"
                        if key in ("n", "unity_crossings")
                        else r.config["units"][r.config["y"]],
                    )
                    if key == "p2p" and r.config["analysis"] == "phase_noise":
                        unit = "dB"
                    if key == "trigger_p2p":
                        unit = r.config["units"][r.config["trigger"]]
                    writer.writerow(
                        [
                            chr(65 + j),
                            r.digest,
                            key,
                            "unsettled" if value is None else value,
                            unit,
                        ]
                    )
        (folder / "caption.txt").write_text(
            "\n".join(captions) + "\n", encoding="utf-8"
        )
        if render:
            proof(folder, settings["width_mm"])
        state = dict(
            schema="figfet.plot/1",
            settings=settings,
            records=data,
            files={
                q: digest((folder / q).read_bytes())
                for q in ("figure.pptx", "caption.txt", "metrics.csv")
            },
        )
        dump(folder / "figure.json", state)
        folder.rename(out)
    return state


def proof(folder, width):
    from render import render
    from print_audit import proof_warnings

    render(folder, ["figure"], check=True, proof_px=820)
    warnings = proof_warnings(
        folder / "figure.pdf", *read_page(folder / "figure.pptx", width)
    )
    if warnings:
        raise ValueError(warnings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "input", type=Path, help="CSV/TSV to inspect or measurement JSON to plot"
    )
    parser.add_argument("output", nargs="?", type=Path)
    parser.add_argument("--width", choices=WIDTHS, default="single")
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--factor")
    parser.add_argument("--keys", nargs=2)
    parser.add_argument("--panel", choices=["a", "b"])
    parser.add_argument("--render", action="store_true")
    a = parser.parse_args()
    try:
        if not a.output:
            table, h = read_table(a.input)
            print(
                json.dumps(
                    dict(
                        columns=list(table),
                        rows=len(next(iter(table.values()))),
                        sha256=h,
                        candidates=suggest(table),
                    ),
                    indent=2,
                )
            )
            return
        records = [record(a.input)]
        if a.compare:
            records.append(record(a.compare))
        report = build(
            records,
            a.output,
            width=a.width,
            keys=a.keys,
            factor=a.factor,
            only="ab".index(a.panel) if a.panel else None,
            render=a.render,
        )
        for run in report["records"]:
            print(
                json.dumps(dict(shown=run["views"], withheld=run["withheld"]), indent=2)
            )
    except (OSError, KeyError, TypeError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
