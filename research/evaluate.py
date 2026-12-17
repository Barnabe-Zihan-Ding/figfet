"""Generate fresh native decks, compare against simulator-side values, and keep failures."""

import argparse
import csv
import json
import math
from pathlib import Path
import shutil
import sys
from cases import config

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skills/figfet/scripts"))
from evidence import analyze, paired, read_table  # noqa: E402
from publish import build, dump  # noqa: E402
from print_audit import audit  # noqa: E402
from render import render  # noqa: E402


def blocked(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


def close(observed, expected):
    return (observed is None and expected is None) or (
        observed is not None
        and expected is not None
        and math.isclose(observed, expected, rel_tol=1e-6, abs_tol=1e-15)
    )


def trial(r, neighbor, data, out):
    path = data / r["csv"]
    d, c = config(r), config(neighbor)
    record = analyze(path, d)
    for key, value in r["metrics"].items():
        if not close(record.metrics[key], value):
            raise AssertionError((key, record.metrics[key], value))
    (factor,) = [k for k in d["conditions"] if d["conditions"][k] != c["conditions"][k]]
    ok = paired(d, c, factor)
    confound = dict(
        c,
        conditions=dict(
            c["conditions"], temperature_c=c["conditions"]["temperature_c"] + 10
        ),
    )
    # A narrow ablation inspects just the named factor. A second reads without the hash.
    naive = confound["conditions"][factor] != d["conditions"][factor]
    guard = blocked(paired, d, confound, factor)
    stale = blocked(read_table, path, c["sha256"])
    accepted = not blocked(read_table, path)
    if not all([ok, guard, stale, accepted, naive]):
        raise AssertionError("check matched, confounded and stale-source controls")
    key = r["id"]
    dump(data / (key + ".json"), d)
    width = "double" if len(record.panels) > 1 else "single"
    state = build([record], out / key, width=width)
    shutil.copyfile(out / key / "figure.pptx", out / "proofs" / (key + ".pptx"))
    return dict(
        case=key,
        points=record.rows,
        metrics=len(r["metrics"]),
        factor=factor,
        paired=int(ok),
        confounded_accepted_factor_only=int(naive),
        confounded_accepted_full=int(not guard),
        stale_accepted_no_hash=int(accepted),
        stale_accepted_full=int(not stale),
        width_mm=round(state["settings"]["width_mm"], 2),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--render", action="store_true")
    a = parser.parse_args()
    records = json.loads((a.data / "manifest.json").read_text())
    out = a.output
    out.mkdir(parents=True, exist_ok=False)
    proofs = out / "proofs"
    proofs.mkdir()
    cases, fail = [], []
    for r in records:
        group = [v for v in records if v["family"] == r["family"]]
        try:
            cases.append(
                trial(r, group[(group.index(r) + 1) % len(group)], a.data, out)
            )
        except Exception as e:
            fail.append([r["id"], repr(e)])
    dump(out / "failures.json", fail)
    if cases:
        with (out / "trials.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=cases[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(cases)
    if fail or len(cases) != 24 or len(set(c["case"] for c in cases)) != 24:
        raise ValueError(f"unexpected cases or failures: {fail}")
    if a.render:
        render(
            proofs, [c["case"] for c in cases], width_px=1400, proof_px=790, check=True
        )
    audits = []
    for c in cases:
        path = proofs / (c["case"] + ".pptx")
        result = audit(
            path, c["width_mm"], pdf=path.with_suffix(".pdf") if a.render else None
        )
        audits.append(result)
    dump(out / "audits.json", audits)
    if any(r["errors"] or r["warnings"] for r in audits):
        raise ValueError("inspect audits.json")
    print(len(cases), "cases,", sum(c["metrics"] for c in cases), "metric checks")


if __name__ == "__main__":
    main()
