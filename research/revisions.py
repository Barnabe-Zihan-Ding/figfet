"""Cyclic replacement experiment on 24 operating points. Keep all failures."""

import argparse
import csv
from pathlib import Path
import sys

from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
from publish import record, dump  # noqa: E402
from native_page import read_page  # noqa: E402
from revise import refresh, verify, native  # noqa: E402


def edit(folder, dest):
    prs = Presentation(str(folder / "figure.pptx"))
    shapes = native(prs)
    a = shapes["panel.0"]["axis"]
    a.left += 6 * 25400
    prs.save(dest / "edited.pptx")
    text = shapes[sorted(shapes)[-1]]["metric"]
    text.text = "999 MHz"
    prs.save(dest / "wrong.pptx")


def observed(path, width_mm):
    _, marks = read_page(path, width_mm)
    # Exclude just the movable label. Every curve and numerical mark must follow the new run.
    sig = [m.signature for m in marks if m.name != "axis"]
    x = next(
        m.center[0] for m in marks if m.groups == ("panel.0",) and m.name == "axis"
    )
    return sig, x


def trial(data, old, new, dest):
    dest.mkdir()
    edit(old, dest)
    r = record(data / (new.name + ".json"))
    result = dest / "merged"
    refresh(old, dest / "edited.pptx", [r], result)
    verify(result, [r])
    try:
        refresh(old, dest / "wrong.pptx", [r], dest / "conflict")
    except ValueError as err:
        if "conflicts" not in str(err):
            raise
    else:
        raise AssertionError("accepted modified numerical claim")
    clean = new / "figure.pptx"
    width = Presentation(str(clean)).slide_width / 25400 * 25.4 / 72
    truth, origin = observed(clean, width)
    out = []
    for arm, p in [
        ("reuse", dest / "edited.pptx"),
        ("rebuild", clean),
        ("merge", result / "figure.pptx"),
    ]:
        sig, x = observed(p, width)
        out.append(
            dict(
                before=old.name,
                after=new.name,
                method=arm,
                fresh=int(truth == sig),
                move_retained=int(abs(x - origin - 6) < 0.001),
            )
        )
    if out[-1]["fresh"] != 1 or out[-1]["move_retained"] != 1:
        raise AssertionError("failed to reconcile")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("trials", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    args.output.mkdir(exist_ok=False, parents=True)
    rows, errors = [], []
    for old in sorted(args.trials.glob("*_[1234]")):
        new = old.with_name(old.name[:-1] + str(int(old.name[-1]) % 4 + 1))
        try:
            rows.extend(trial(args.data, old, new, args.output / old.name))
        except Exception as err:
            errors.append([old.name, repr(err)])
    dump(args.output / "errors.json", errors)
    if rows:
        with (args.output / "revisions.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    if errors or len(rows) != 72:
        raise ValueError(errors or "expected exactly 24 full trials")
    for arm in ("reuse", "rebuild", "merge"):
        data = [row for row in rows if row["method"] == arm]
        print(
            arm,
            len(data),
            sum(r["fresh"] for r in data),
            sum(r["move_retained"] for r in data),
        )


if __name__ == "__main__":
    main()
