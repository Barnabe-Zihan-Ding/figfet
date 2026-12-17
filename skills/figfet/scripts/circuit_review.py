#!/usr/bin/env python3
"""Compare imported circuit revisions or a full view and a named cell detail."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


def _check(graph):
    if graph.get("schema") != "figfet.netlist/1":
        raise ValueError("expected a netlist.py projection")
    for k, d in graph["instances"].items():
        if k != d["id"] or not isinstance(d["pins"], dict):
            raise ValueError(f"inconsistent instance {k}")


def _read_source(graph, path):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != graph.get("source_sha256"):
        raise ValueError(f"source hash mismatch for {Path(path).name}")
    return data.decode("utf-8-sig").splitlines()


def _only_order(old, new, left, right):
    # The projection does not capture model values or ignored directives. Certify
    # a permutation only from the original bytes and only within the same cell.
    if len(left) != len(right) or old["cells"].keys() != new["cells"].keys():
        return False
    if any(s.lstrip().startswith("+") or s.rstrip().endswith("\\") for s in left + right):
        return False
    changed = {i for i, (a, b) in enumerate(zip(left, right), 1) if a != b}
    if not changed:
        return False
    for cell, section in old["cells"].items():
        rows = {d["line"] for d in section["instances"].values()}
        if rows != {d["line"] for d in new["cells"][cell]["instances"].values()}:
            return False
        if Counter(left[i - 1] for i in rows) != Counter(right[i - 1] for i in rows):
            return False
        changed -= rows
    return not changed


def _definitions(graph):
    # Include collapsed definitions in a review, even if the visible pins agree.
    return {
        cell: (item["ports"], {k: d["card"] for k, d in item["instances"].items()})
        for cell, item in graph["cells"].items()
    }


def _opaque(graph):
    return [
        f"{cell or '<top>'}/{k}"
        for cell, item in graph["cells"].items()
        for k, d in item["instances"].items()
        if d["kind"] == "opaque"
    ]


def _printed(graph, key):
    if "drawing" not in graph:
        return None
    view = graph["drawing"]["view"]
    if key not in view["devices"]:
        return None
    name = key.split("/")[-1]
    return view.get("names", {}).get(key, name[0] + "_" + name[1:] if len(name) > 1 else name)


def _node_labels(graph):
    view = graph.get("drawing", {}).get("view", {})
    shown = {row[0] for group in ("rails", "ports", "tags") for row in view.get(group, [])}
    return {k: view.get("labels", {}).get(k, k) for k in shown}


def _parameter_text(item):
    # Field order and representation can matter. Never equate parameter expressions.
    tokens = re.split(r"[\s(),]+", item["card"].strip())
    skip = len(item["pins"]) + 1 + int(item["model"] is not None)
    return tokens[skip:]


def _mapping(keys, targets, explicit, default, kind):
    if (
        not isinstance(explicit, dict)
        or set(explicit) - keys
        or any(not isinstance(v, str) or v not in targets for v in explicit.values())
    ):
        raise ValueError(f"{kind} links require existing one-to-one source and destination IDs")
    result = {k: explicit.get(k, default(k)) for k in sorted(keys)}
    if len(set(result.values())) != len(result):
        raise ValueError(f"ambiguous {kind} links, review split or merged entities")
    return result


def _marks(graph):
    """Return mapped source pins with the actual exposed net stored by the drawing."""
    drawing = graph.get("drawing", {})
    if not drawing:
        return {}
    labels = drawing["logical"]
    pins = dict(labels)
    for prefix, rule in drawing.get("transmission_gates", {}).items():
        for key in ("A", "B", "EN", "EN_BAR"):
            names = rule[key] if isinstance(rule[key], list) else [rule[key]]
            for name in names:
                pins[name] = labels[prefix + "." + key]
    bad = {}
    for key, item in graph["instances"].items():
        if key in drawing["omitted_sources"]:
            continue
        for pin, net in item["pins"].items():
            full = key + (":" if item["kind"] == "cell" else ".") + pin
            if pin == "B" and item["kind"] in ("nmos", "pmos"):
                actual = drawing["body_ties"].get(key)
            else:
                actual = pins.get(full)
            if actual != net:
                bad[full] = dict(source=net, drawing=actual)
    return bad


def review(before, after, *, sources=None, detail=None, links=None, results=()):
    """Return review reasons and the downstream results to withhold. Never edit inputs."""
    _check(before)
    _check(after)
    links = {} if links is None else links
    if not isinstance(links, dict) or set(links) - {"instances", "nets"}:
        raise ValueError("links may contain instances and nets")
    if before["dialect"] != after["dialect"]:
        raise ValueError("use the same netlist dialect")
    pending, invalid = set(), set()
    previous, current = before["instances"], after["instances"]
    prefix = ""
    aliases = {}
    if detail:
        block = before["boundaries"].get(detail)
        if not block or not block["expanded"] or block["model"] != after["cell"]:
            raise ValueError(
                "expand the named instance in the full view and select its cell in the detail"
            )
        prefix = detail + "/"
        previous = {k: d for k, d in previous.items() if k.startswith(prefix)}
        aliases = {v: k for k, v in block["pins"].items()}
        if len(aliases) != len(block["pins"]) or "0" in block["pins"]:
            raise ValueError("aliased formal pins require separate instance-level review")
    elif before["cell"] != after["cell"]:
        raise ValueError("choose the same cell or specify --detail")
    if not previous or not current:
        invalid.add("empty_view")
    related = _mapping(
        set(previous),
        set(current),
        links.get("instances", {}),
        lambda key: key[len(prefix) :],
        "instance",
    )
    left_nodes = {v for d in previous.values() for v in d["pins"].values()}
    right_nodes = {v for d in current.values() for v in d["pins"].values()}

    def normalize(net):
        return aliases.get(net, net.removeprefix(prefix))

    node_map = _mapping(left_nodes, right_nodes, links.get("nets", {}), normalize, "net")
    if any(k == "0" or v == "0" for k, v in links.get("nets", {}).items()):
        raise ValueError("ground cannot be relabeled through a net link")
    removed = sorted(k for k, v in related.items() if v not in current)
    added = sorted(set(current) - set(related.values()))
    if removed or added:
        invalid.add("unmatched_entities")
    matched = {k: v for k, v in related.items() if v in current}
    renamed = {k: v for k, v in matched.items() if k[len(prefix) :] != v}
    renamed_nets = {k: v for k, v in node_map.items() if normalize(k) != v}
    if renamed or renamed_nets:
        pending.add("renamed_entities")
    labels, pins, parameters, models = {}, {}, {}, {}
    for old, new in matched.items():
        a, b = previous[old], current[new]
        if (a["kind"], a["model"]) != (b["kind"], b["model"]):
            models[old] = [[d["kind"], d["model"]] for d in (a, b)]
        for terminal in sorted(a["pins"].keys() | b["pins"].keys()):
            expect = node_map.get(a["pins"].get(terminal))
            actual = b["pins"].get(terminal)
            if expect != actual:
                pins[f"{old}.{terminal}"] = [expect, actual]
        if _parameter_text(a) != _parameter_text(b):
            parameters[old] = [a["card"], b["card"]]
        left, right = _printed(before, old), _printed(after, new)
        if left != right and left and right:
            labels[f"device:{old}"] = [left, right]
        if (left is None) != (right is None):
            pending.add("different_device_visibility")
    left, right = _node_labels(before), _node_labels(after)
    for k, v in node_map.items():
        if k in left and v in right and left[k] != right[v]:
            labels[f"net:{k}"] = [left[k], right[v]]
    if labels:
        pending.add("label_drift")
    if pins:
        invalid.add("terminal_changed")
    if parameters:
        invalid.add("parameter_changed")
    if models:
        invalid.add("model_or_device_changed")
    if not detail and before.get("drawing") != after.get("drawing"):
        pending.add("drawing_changed")
    opaque, directives, mismatches = {}, {}, {}
    for role, graph in (("before", before), ("after", after)):
        opaque[role] = sorted(_opaque(graph))
        directives[role] = graph["unresolved_directives"]
        mismatches[role] = _marks(graph)
        if opaque[role] or directives[role]:
            invalid.add("unresolved_source")
        if mismatches[role]:
            invalid.add("drawing_pin_mismatch")

    a, b = _definitions(before), _definitions(after)
    changed = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    if changed or before["models"] != after["models"]:
        invalid.add("source_definition_changed")
    changed_cards = {}
    for cell in changed:
        previous_cards = a.get(cell, ([], {}))[1]
        next_cards = b.get(cell, ([], {}))[1]
        changed_cards[cell] = sorted(
            key
            for key in previous_cards.keys() | next_cards.keys()
            if previous_cards.get(key) != next_cards.get(key)
        )
    digests = [g.get("source_sha256") for g in (before, after)]
    order = False
    if sources:
        rows = [_read_source(g, p) for g, p in zip((before, after), sources)]
        order = _only_order(before, after, *rows) and not changed
    if not all(digests):
        invalid.add("source_hash_missing")
        state = "unverified"
    elif digests[0] == digests[1]:
        state = "unchanged"
    elif order:
        state = "order_only"
    else:
        state = "changed"
        invalid.add("source_hash_changed")
    linked = sorted(set(results))
    return dict(
        schema="figfet.circuit-review/1",
        needs_review=bool(pending or invalid),
        source=state,
        source_hashes=digests,
        source_cells=changed,
        changed_cards=changed_cards,
        detail=detail,
        review_reasons=sorted(pending | invalid),
        invalidation_reasons=sorted(invalid),
        results_stale=bool(invalid),
        dependent_results=linked,
        invalidated_results=linked if invalid else [],
        matched=len(matched),
        removed=removed,
        added=added,
        renamed=renamed,
        renamed_nets=renamed_nets,
        terminal_changes=pins,
        model_changes=models,
        parameter_changes=parameters,
        label_changes=labels,
        opaque=opaque,
        unresolved_directives=directives,
        drawing_mismatches=mismatches,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--sources", nargs=2, type=Path, metavar=("OLD", "NEW"))
    parser.add_argument("--detail", metavar="EXPANDED_INSTANCE")
    parser.add_argument("--links", type=Path)
    parser.add_argument("--result", action="append", default=[], metavar="ID")
    args = parser.parse_args()

    def load(path):
        return json.loads(path.read_text(encoding="utf-8"))

    try:
        report = review(
            load(args.before),
            load(args.after),
            sources=args.sources,
            detail=args.detail,
            links=load(args.links) if args.links else None,
            results=args.result,
        )
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(report["needs_review"])


if __name__ == "__main__":
    raise SystemExit(main())
