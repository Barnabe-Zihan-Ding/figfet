"""Resolve explicit paper tokens from verified figure folders. Produce a separate draft."""

import argparse
import csv
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from evidence import digest
from publish import dump, record
from revise import verify

TOKEN = re.compile(
    r"\[\[([A-Za-z][A-Za-z0-9_-]*)\.([AB])\.([a-z0-9_]+)\|([^|\]\s]+)\|([0-9])\]\]"
)
PREFIX = {
    "f": 1e-15,
    "p": 1e-12,
    "n": 1e-9,
    "u": 1e-6,
    "µ": 1e-6,
    "m": 1e-3,
    "k": 1e3,
    "M": 1e6,
    "G": 1e9,
}


def resolve(spec):
    spec = Path(spec)
    cfg = json.loads(spec.read_text(encoding="utf-8"))
    template = (spec.parent / cfg["template"]).read_text(encoding="utf-8")
    values = {}
    for name, item in cfg["figures"].items():
        root = spec.parent / item["folder"]
        records = [record(spec.parent / v) for v in item["inputs"]]
        verify(root, records)
        with (root / "metrics.csv").open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                key = (name, row["run"], row["metric"])
                if key in values:
                    raise ValueError(f"duplicate {key}")
                values[key] = row
    refs = []

    def replace(match):
        name, run, key, unit, decimals = match.groups()
        row = values[name, run, key]
        current = row["unit"]
        if current == unit:
            scale = 1
        elif (
            current in {"s", "V", "Hz", "A", "W", "F"}
            and unit[1:] == current
            and unit[0] in PREFIX
        ):
            scale = PREFIX[unit[0]]
        else:
            raise ValueError(f"unit mismatch: {current} vs {unit}")
        val = float(row["value"]) / scale
        if not math.isfinite(val):
            raise ValueError("invalid conversion")
        text = format(val, "." + decimals + "f")
        if val and float(text) == 0:
            raise ValueError(
                "rounded a nonzero quantity to zero; change unit or precision"
            )
        refs.append(
            dict(
                token=match[0], text=text, unit=unit, source_sha256=row["source_sha256"]
            )
        )
        return text

    text = TOKEN.sub(replace, template)
    if "[[" in text or "]]" in text or not refs:
        raise ValueError("malformed or missing metric token")
    return text, dict(template_sha256=digest(template.encode()), uses=refs)


def write(spec, out):
    out = Path(out).resolve()
    if out.exists():
        raise FileExistsError("choose a fresh folder")
    text, links = resolve(spec)
    out.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        folder = Path(tmp) / "result"
        folder.mkdir()
        (folder / "draft.txt").write_text(text, encoding="utf-8")
        dump(folder / "bindings.json", links)
        folder.rename(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    try:
        write(a.spec, a.out)
    except (OSError, ValueError, KeyError, TypeError) as err:
        p.error(str(err))
