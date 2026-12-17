"""Prepare blank reader sheets and a private allocation key. Collect no ratings."""

import argparse
from collections import Counter
import csv
from itertools import product
from pathlib import Path
import random


METHODS = ("direct", "style", "frozen", "full")
BRIEFS = ("trace", "choose", "revise")
DESIGNS = tuple(f"F{i}D{j}" for i in range(1, 7) for j in range(1, 5))
FIELDS = (
    "condition_answer",
    "technical_answer",
    "unit",
    "supporting_mark",
    "response_seconds",
    "readability_1_5",
    "visual_order_1_5",
    "edit_seconds",
    "edit_status",
    "notes",
)


def assignment(seed, blocks):
    if blocks < 1:
        raise ValueError("Provide at least one complete block")
    rng = random.Random(seed)
    mapping = []
    for block in range(blocks):
        # Each reader sees every design once. Every design crosses three briefs
        # and four methods exactly once within each complete block of readers.
        methods = rng.sample(METHODS, 4)
        briefs = rng.sample(BRIEFS, 3)
        designs = list(DESIGNS)
        rng.shuffle(designs)
        shifts = list(product(range(4), range(3)))
        rng.shuffle(shifts)
        counts = Counter()
        for j, (m, q) in enumerate(shifts):
            reader = f"R{12 * block + j + 1:03d}"
            order = list(range(24))
            rng.shuffle(order)
            exposure = Counter()
            for position, slot in enumerate(order, 1):
                cell = (designs[slot], briefs[(slot + q) % 3], methods[(slot + m) % 4])
                counts[cell] += 1
                exposure[cell[1:]] += 1
                mapping.append((reader, position, f"{rng.getrandbits(64):016x}", *cell))
            if exposure != Counter({k: 2 for k in product(BRIEFS, METHODS)}):
                raise RuntimeError("Unequal within-reader allocation")
        if counts != Counter(product(DESIGNS, BRIEFS, METHODS)):
            raise RuntimeError("Missing or repeated design cells")
    if len({r[2] for r in mapping}) != len(mapping):
        raise RuntimeError("Duplicate anonymous token")
    return mapping


def write(path, header, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def prepare(folder, seed, blocks):
    mapping = assignment(seed, blocks)
    folder.mkdir(parents=True)
    write(
        folder / "private-key.csv",
        ("reader", "position", "token", "design", "brief", "method"),
        mapping,
    )
    for reader in sorted({r[0] for r in mapping}):
        write(
            folder / f"{reader}.csv",
            ("position", "token", *FIELDS),
            ([r[1], r[2]] + [""] * len(FIELDS) for r in mapping if r[0] == reader),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--blocks", type=int, default=1)
    args = parser.parse_args()
    prepare(args.folder, args.seed, args.blocks)
