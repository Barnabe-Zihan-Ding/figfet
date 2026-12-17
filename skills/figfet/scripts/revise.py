"""Merge placement edits onto freshly computed plots in a new folder."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE_TYPE

from colors import INK, BLUE, RED, ORANGE
from evidence import digest
from native_page import _semantic, read_page
from publish import record, build, dump, proof

LABELS = {"metric", "quantity", "axis", "key.0", "key.1"}


def baseline(folder):
    manifest = json.loads((folder / "figure.json").read_text(encoding="utf-8"))
    if manifest.get("schema") != "figfet.plot/1":
        raise ValueError("expected a FigFET plot manifest")
    files = manifest["files"]
    required = {"caption.txt", "metrics.csv", "figure.pptx"}
    if set(files) not in (required, required | {"generated.pptx"}):
        raise ValueError("incomplete plot manifest")
    for key in files:
        if digest((folder / key).read_bytes()) != files[key]:
            raise ValueError(
                f"{key} changed in the master folder; restore the master and keep edits separate"
            )
    return manifest


def validate(inputs, manifest, *, refresh=False):
    previous = manifest["records"]
    if len(inputs) != len(previous):
        raise ValueError("record count changed; re-plan the figure")
    for r, item in zip(inputs, previous):
        old = item["definition"]
        cur = r.config
        if not refresh:
            if (
                r.digest != item["source_sha256"]
                or r.metrics != item["metrics"]
                or cur != old
            ):
                raise ValueError(
                    "plot, conditions or source no longer match the supplied record"
                )
            continue
        stable = (
            "analysis",
            "family",
            "x",
            "y",
            "units",
            "trigger",
            "event",
            "phase_deg",
            "expected_sign",
            "reference",
            "signal",
            "domain",
            "pin_w",
            "end_error",
            "trigger_label",
            "xlabel",
            "ylabel",
        )
        if old["analysis"] == "phase_noise":
            stable += ("band_edges_hz", "start", "stop", "carrier_hz", "spur_policy")
        for name in stable:
            if old.get(name) != cur.get(name):
                raise ValueError(
                    f"measurement identity changed: {name}. Build a new figure"
                )
        old_c = old.get("conditions", {})
        new_c = cur.get("conditions", {})
        if old_c.keys() != new_c.keys():
            raise ValueError(
                "changed condition fields; confirm a fresh figure definition"
            )
        if manifest["settings"]["factor"]:
            f = manifest["settings"]["factor"]
            if old_c.get(f) != new_c.get(f):
                raise ValueError(
                    "legend condition changed; provide new keys in a fresh comparison"
                )
        same_bytes = r.digest == item["source_sha256"]
        if same_bytes and (
            old_c != new_c
            or any(
                old.get(k) != cur.get(k)
                for k in (
                    "source",
                    "source_sha256",
                    "deck_sha256",
                    "stage",
                    "noise",
                    "sample_rate_hz",
                    "tone_hz",
                )
            )
        ):
            raise ValueError("unchanged data with changed provenance or stimulus")
        ids = [v["id"] for v in item["views"]]
        if any(int(v.split(".")[1]) >= len(r.panels) for v in ids):
            raise ValueError("requested measurement no longer available")
        if manifest["settings"]["only"] is None and len(ids) != len(r.panels):
            raise ValueError("panel count changed; re-plan")
        for view in item["views"]:
            p = r.panels[int(view["id"].split(".")[1])]
            # With no explicit limits the offset sweep itself defines the band.
            if old["analysis"] == "phase_noise" and view["domain"] != [
                min(p.x),
                max(p.x),
            ]:
                raise ValueError(
                    "phase-noise frequency range changed. Build a new figure"
                )
            if (view["x"], view["y"], view["metric"]) != (
                p.xlabel,
                p.ylabel,
                p.highlight,
            ):
                raise ValueError(
                    "panel meaning changed; review before replacing the old plot"
                )


def native(prs):
    if len(prs.slides) != 1:
        raise ValueError("expected exactly one page")
    index = {}
    for group in prs.slides[0].shapes:
        if group.shape_type != MSO_SHAPE_TYPE.GROUP or group.name in index:
            raise ValueError("unrecognized panel or duplicate group")
        index[group.name] = {}
        for obj in group.shapes:
            if obj.name in LABELS:
                if obj.name in index[group.name]:
                    raise ValueError("duplicate annotation")
                index[group.name][obj.name] = obj
    return index


def _check_legend_colors(marks):
    inks = {(m.groups, m.name): m.ink for m in marks}
    for m in marks:
        if m.name not in ("key.0", "key.1"):
            continue
        series = m.name.split(".")[-1]
        line = inks.get((m.groups, "Legend " + series))
        trace = inks.get((m.groups, "trace." + series))
        if (
            not line
            or line != trace
            or any(run[-1] not in ("#" + INK, line) for run in m.runs)
        ):
            raise ValueError(
                f"{m.name} legend text must be black or match its line sample and trace"
            )


def _edit_label(shape, mod):
    shape.left += mod["dx"]
    shape.top += mod["dy"]
    if mod["color"]:
        shape.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(
            mod["color"]
        )


def patches(base, edited, width):
    # Compare every positioned native object. Only specific label fields may differ.
    (w, h), masters = read_page(base, width)
    size, marks = read_page(edited, width)
    if size != (w, h) or len(masters) != len(marks):
        raise ValueError("canvas or object count changed")
    original = native(Presentation(str(base)))
    draft = native(Presentation(str(edited)))
    changes = []
    for old, new in zip(masters, marks):
        if (old.groups, old.name, old.kind) != (new.groups, new.name, new.kind):
            raise ValueError(f"object identity or order changed at {old.name}")
        if old.signature == new.signature:
            continue
        if old.name not in LABELS or len(old.groups) != 1:
            raise ValueError(
                f"changed data, tick or geometry in {old.groups} / {old.name}"
            )
        if old.text != new.text:
            raise ValueError(
                f"edited {old.name} conflicts with the record: {old.text!r} -> {new.text!r}"
            )
        key = old.groups[0]
        a, b = original[key][old.name], draft[key][old.name]
        dx, dy = b.left - a.left, b.top - a.top
        if a.rotation != b.rotation or a.width != b.width or a.height != b.height:
            raise ValueError("resized or rotated label")
        placed = (new.a[0] - old.a[0], new.a[1] - old.a[1])
        if abs(placed[0] - dx / 25400) > 0.001 or abs(placed[1] - dy / 25400) > 0.001:
            raise ValueError("panel transform changed")
        color = None
        if old.runs != new.runs:
            if (
                len(new.runs) != 1
                or len(old.runs) != 1
                or new.runs[0][:-1] != old.runs[0][:-1]
                or new.runs[0][-1][1:] not in (INK, BLUE, RED, ORANGE)
            ):
                raise ValueError("unreviewed type or palette change")
            color = new.runs[0][-1][1:]
        if not (dx or dy or color):
            raise ValueError(f"unrecognized change to {old.name}")
        change = dict(panel=key, label=old.name, dx=dx, dy=dy, color=color)
        # Replay only supported edits on the in-memory original. A legal move
        # must not conceal a changed fill, paragraph alignment or other styling.
        _edit_label(a, change)
        if _semantic(a._element) != _semantic(b._element):
            raise ValueError(f"unsupported styling or geometry on {old.name}")
        changes.append(change)
    _check_legend_colors(marks)
    return changes


def apply(path, changed, width):
    prs = Presentation(str(path))
    targets = native(prs)
    for mod in changed:
        _edit_label(targets[mod["panel"]][mod["label"]], mod)
    if changed:
        prs.save(path)
    (w, h), marks = read_page(path, width)
    _check_legend_colors(marks)
    # Header and abscissa shifts must stay in the original annotation bands.
    for change in changed:
        same = [m for m in marks if m.groups == (change["panel"],)]
        frame = next(m.box for m in same if m.name == "Frame")
        q = next(m for m in same if m.name == change["label"])
        x, y = q.center
        if min(q.box[0], q.box[1], w - q.box[2], h - q.box[3]) < -0.05:
            raise ValueError("moved label leaves the page")
        if abs(change["dx"]) > 12 * 25400 or abs(change["dy"]) > 3 * 25400:
            raise ValueError("movement exceeds the local annotation band")
        if q.name in ("metric", "key.0", "key.1"):
            left, top, right, bottom = next(
                m.box for m in same if m.name == "Legend area"
            )
            a, b, c, d = q.box
            if a < left or b < top or c > right or d > bottom:
                raise ValueError("moved label leaves the in-frame legend area")
        elif (
            q.name == "quantity"
            and y + 5 >= frame[1]
            or q.name == "axis"
            and y - 5 <= frame[3] + 11
        ):
            raise ValueError("moved label touches the trace or tick band")
        if q.name in ("key.0", "key.1") and change["dx"] < 0:
            raise ValueError("legend text moved toward its line sample")


def refresh(previous, edited, records, out, *, render=False):
    previous = Path(previous)
    out = Path(out).resolve()
    if out.exists():
        raise FileExistsError("choose a fresh revision directory")
    old = baseline(previous)
    validate(records, old, refresh=True)
    settings = old["settings"]
    base = "generated.pptx" if "generated.pptx" in old["files"] else "figure.pptx"
    changed = patches(previous / base, edited, settings["width_mm"])
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as work:
        target = Path(work) / "new"
        fresh = build(
            records,
            target,
            **{k: settings[k] for k in ("width", "only", "keys", "factor")},
        )
        native_file = target / "figure.pptx"
        clean = target / "generated.pptx"
        clean.write_bytes(native_file.read_bytes())
        apply(native_file, changed, settings["width_mm"])
        if patches(clean, native_file, settings["width_mm"]) != changed:
            raise ValueError("unexpected changes after native readback")
        for f in (clean, native_file):
            fresh["files"][f.name] = digest(f.read_bytes())
        report = []
        for a, b in zip(old["records"], fresh["records"]):

            def diff(k):
                x, y = a[k], b[k]
                return {
                    n: [x.get(n), y.get(n)]
                    for n in sorted(set(x) | set(y))
                    if x.get(n) != y.get(n)
                }

            report.append(
                dict(
                    before=a["source_sha256"],
                    after=b["source_sha256"],
                    metrics=diff("metrics"),
                    definition=diff("definition"),
                )
            )
        fresh["revision"] = dict(
            previous=old["files"]["figure.pptx"],
            edited=digest(Path(edited).read_bytes()),
            changes=report,
            placements=changed,
        )
        dump(target / "figure.json", fresh)
        if render:
            proof(target, settings["width_mm"])
        target.rename(out)
    return fresh


def verify(folder, records):
    folder = Path(folder)
    m = baseline(folder)
    validate(records, m)
    st = m["settings"]
    # Check the visible plot against a clean recomputation, including data geometry.
    with TemporaryDirectory() as tmp:
        working = Path(tmp) / "proof"
        rebuilt = build(
            records, working, **{k: st[k] for k in ("width", "only", "keys", "factor")}
        )
        if m["records"] != rebuilt["records"] or st != rebuilt["settings"]:
            raise ValueError("measurement metadata differs from recomputation")
        for name in ("metrics.csv", "caption.txt"):
            if m["files"][name] != rebuilt["files"][name]:
                raise ValueError(f"recomputed {name} differs")
        changes = patches(
            working / "figure.pptx", folder / "figure.pptx", st["width_mm"]
        )
        if changes != m.get("revision", {}).get("placements", []):
            raise ValueError("native edits differ from the declared revision")
    return True


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("definition", type=Path)
    p.add_argument("--compare", type=Path)
    p.add_argument("--edited", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--render", action="store_true")
    args = p.parse_args()
    try:
        records = [record(args.definition)]
        if args.compare:
            records.append(record(args.compare))
        if args.out:
            state = refresh(
                args.folder,
                args.edited or args.folder / "figure.pptx",
                records,
                args.out,
                render=args.render,
            )
            print(json.dumps(state["revision"], ensure_ascii=False, indent=2))
        elif args.edited or args.render:
            p.error("use --out for a revision")
        else:
            verify(args.folder, records)
            print("Verified native plot, source, metrics and caption.")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
