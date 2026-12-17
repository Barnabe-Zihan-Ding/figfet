#!/usr/bin/env python3
"""Compare an orthogonal wire drawing to an independently transcribed pin list."""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path


def point(value):
    if not (
        isinstance(value, (list, tuple)) and len(value) == 2 and all(type(c) is int for c in value)
    ):
        raise ValueError(f"expected integer coordinate pair, got {value!r}")
    return tuple(value)


def audit(spec):
    """Return errors. Group wires by geometric continuity, never by net name."""
    expected = spec["expected"]
    pins = {k: point(v) for k, v in spec["pins"].items()}
    dots = {point(d) for d in spec.get("dots", [])}
    if (
        not pins
        or not isinstance(expected, dict)
        or not all(isinstance(n, str) and n.strip() for n in expected.values())
    ):
        raise ValueError("provide named pins and nonempty expected net names")
    if set(expected) != set(pins):
        raise ValueError(f"pin set differs: {sorted(set(expected) ^ set(pins))}")
    segments = []
    for wire in spec["wires"]:
        if len(wire) < 2:
            raise ValueError("wire needs two or more points")
        pts = list(map(point, wire))
        for a, b in zip(pts, pts[1:]):
            if (a[0] == b[0]) == (a[1] == b[1]):
                raise ValueError(f"diagonal or zero-length segment at {a}, {b}")
            segments.append(tuple(sorted((a, b))))
    if not segments:
        raise ValueError("empty wiring")
    parent = list(range(len(segments)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    errors = []
    # Only an endpoint, dot or component pin can introduce a connection.
    # A bare interior crossing of perpendicular segments is deliberately absent.
    ends = {p for s in segments for p in s}
    at = defaultdict(list)
    for key, coord in pins.items():
        at[coord].append(key)
    hits = {}
    for p in sorted(ends | dots | set(at)):
        touching = []
        directions = set()
        for i, (a, b) in enumerate(segments):
            if not all(a[k] <= p[k] <= b[k] for k in (0, 1)):
                continue
            touching.append(i)
            for other in (a, b):
                if other == p:
                    continue
                direction = tuple((v > u) - (v < u) for u, v in zip(p, other))
                if direction in directions:
                    errors.append(f"overlap at {p}")
                directions.add(direction)
        if not touching:
            errors.append(f"unwired pin or dot at {p} {at[p]}")
            continue
        branches = len(directions) + len(at[p])
        if branches < 2:
            errors.append(f"dangling endpoint at {p}")
        if branches >= 3 and p not in dots:
            errors.append(f"missing junction dot at {p}")
        if branches < 3 and p in dots:
            errors.append(f"unnecessary dot at {p}")
        for i in touching[1:]:
            parent[root(i)] = root(touching[0])
        hits[p] = touching[0]

    islands, nets = defaultdict(set), defaultdict(set)
    for name, coord in pins.items():
        if coord in hits:
            group = root(hits[coord])
            islands[group].add(expected[name])
            nets[expected[name]].add(group)
    for i in sorted({root(i) for i in range(len(segments))}):
        if not islands[i]:
            errors.append(f"wire without pins near {segments[i][0]}")
        if len(islands[i]) > 1:
            errors.append(f"short near {segments[i][0]}: {sorted(islands[i])}")
    for net in sorted(set(expected.values())):
        if len(nets[net]) != 1:
            errors.append(f"open net {net}: {len(nets[net])} connected parts")
    return sorted(set(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("drawing", type=Path)
    args = parser.parse_args()
    try:
        errors = audit(json.loads(args.drawing.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(str(exc))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Wiring matches the declared pins and nets.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
