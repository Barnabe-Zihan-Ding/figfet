#!/usr/bin/env python3
"""Read a structural SPICE or Spectre subset without evaluating expressions or commands."""

import argparse
import hashlib
import json
import re
import tempfile
from pathlib import Path


def _lines(text, spectre):
    """Keep the first source line on a continuation. A SPICE title starts with *."""
    group = None
    continued = False
    for num, raw in enumerate(text.splitlines(), 1):
        s = re.split(r"//" if spectre else r"[;$]", raw, maxsplit=1)[0].strip()
        if not s or s.startswith("*"):
            continue
        if continued or (not spectre and s.startswith("+")):
            if group is None:
                raise ValueError(f"line {num}: orphan continuation")
            s = group[1] + " " + (s if continued else s[1:].strip())
            num = group[0]
        elif group:
            yield group
        continued = spectre and s.endswith("\\")
        group = num, s[:-1].strip() if continued else s
    if continued:
        raise ValueError("dangling continuation")
    if group:
        yield group


def _tokens(s):
    # Parentheses may surround an ordered node list. Preserve the raw text separately.
    return s.replace("(", " ").replace(")", " ").replace(",", " ").split()


def _positional(tokens):
    for i, token in enumerate(tokens):
        if "=" in token or token.lower() in ("params:", "parameters"):
            return tokens[:i]
    return tokens


def _definitions(text, spectre):
    cells = {"": {"ports": [], "rows": []}}
    cell = ""
    models, ignored, hazards = {}, [], []
    control = False
    for num, row in _lines(text, spectre):
        words = _tokens(row)
        if not words:
            raise ValueError(f"line {num}: empty statement")
        tag = words[0].lower()
        if not spectre and (control or tag == ".control"):
            control = tag != ".endc"
            ignored.append(dict(line=num, reason="control"))
            continue
        if not spectre and tag == ".end":
            break
        if tag == ("subckt" if spectre else ".subckt"):
            parts = _positional(words[1:])
            if cell or not parts or parts[0] in cells or len(set(parts[1:])) != len(parts[1:]):
                raise ValueError(f"line {num}: invalid or nested subcircuit")
            cell = parts[0]
            cells[cell] = dict(ports=parts[1:], rows=[])
        elif tag == ("ends" if spectre else ".ends"):
            if not cell or (len(words) > 1 and words[1] != cell):
                raise ValueError(f"line {num}: unmatched ends")
            cell = ""
        elif tag == ("model" if spectre else ".model"):
            if cell or len(words) < 3 or words[1] in models:
                raise ValueError(f"line {num}: local, invalid or duplicate model")
            models[words[1]] = words[2].lower()
        elif (not spectre and tag.startswith(".")) or (
            spectre
            and tag
            in {"include", "ahdl_include", "parameters", "global", "simulator", "save", "options"}
        ):
            item = dict(line=num, reason=tag)
            if (
                tag
                not in {
                    ".options",
                    ".option",
                    ".save",
                    ".probe",
                    ".print",
                    ".plot",
                    ".param",
                    ".temp",
                    ".op",
                    ".tran",
                    ".ac",
                    ".dc",
                    ".ic",
                    ".nodeset",
                    ".meas",
                    ".measure",
                    ".noise",
                    ".four",
                    "parameters",
                    "save",
                    "options",
                }
                and row != "simulator lang=spectre"
                and words != ["global", "0"]
            ):
                hazards.append(item)
            ignored.append(item)
        else:
            cells[cell]["rows"].append((num, row))
    if cell or control:
        raise ValueError("unterminated subcircuit or control section")
    return cells, models, ignored, hazards


def _device(num, raw, spectre, models, cells):
    f = _tokens(raw)
    name = f[0]
    if "/" in name or name.startswith("@"):
        raise ValueError(f"line {num}: slash and @ reserved for hierarchy and ports")
    tag = name[0].upper()
    model = None
    if spectre:
        match = re.fullmatch(r"(\S+)\s*\(([^()]*)\)\s+(\S+)(?:\s+.*)?", raw)
        if not match:
            raise ValueError(f"line {num}: expected instance (nodes) master ...")
        name, args, model = match.groups()
        nodes = _tokens(args)
        family = models.get(model, model)
        tag = (
            "X"
            if model in cells
            else {
                "resistor": "R",
                "capacitor": "C",
                "inductor": "L",
                "isource": "I",
                "vsource": "V",
                "nmos": "M",
                "pmos": "M",
                "npn": "Q",
                "pnp": "Q",
            }.get(family, "?")
        )
    elif tag == "X":
        args = _positional(f[1:])
        if len(args) < 2:
            raise ValueError(f"line {num}: incomplete subcircuit call")
        nodes, model = args[:-1], args[-1]
    elif tag in ("M", "Q", "R", "C", "L", "I", "V"):
        n = 4 if tag == "M" else (3 if tag == "Q" else 2)
        if len(f) < n + 2:
            raise ValueError(f"line {num}: incomplete {tag} card")
        nodes = f[1 : n + 1]
        if tag in ("M", "Q"):
            model = f[n + 1]
        if tag == "Q" and models.get(model) not in {"npn", "pnp"}:
            raise ValueError(f"line {num}: BJT requires three nodes and a known model")
    else:
        return dict(id=name, line=num, kind="opaque", pins={}, card=raw, model=None)
    if not nodes or any("/" in v or "=" in v for v in nodes):
        raise ValueError(f"line {num}: invalid node list")
    if tag == "X" and model in cells:
        names = cells[model]["ports"]
        kind = "cell"
    elif tag in ("M", "Q"):
        names = list("DGSB" if tag == "M" else "CBE")
        family = models.get(model, model.lower() if not spectre else model)
        allowed = ("nmos", "pmos") if tag == "M" else ("pnp", "npn")
        kind = family if family in allowed else "opaque"
    elif tag in ("V", "I", "R", "C", "L"):
        names = ["P", "N"] if tag in ("V", "I") else ["A", "B"]
        kind = tag
    else:
        names = [str(i + 1) for i in range(len(nodes))]
        kind = "opaque"
    if len(names) != len(nodes):
        raise ValueError(f"line {num}: port count mismatch for {name}")
    return dict(id=name, line=num, kind=kind, pins=dict(zip(names, nodes)), model=model, card=raw)


def parse(text, dialect="spice", cell=None, expand=()):
    """Return the projected graph. Repeated --expand paths open just the named cells."""
    if dialect not in ("spice", "spectre"):
        raise ValueError("expected spice or spectre")
    spectre = dialect == "spectre"
    cells, models, ignored, hazards = _definitions(text if spectre else text.lower(), spectre)
    cell = (cell if spectre or not cell else cell.lower()) or ""
    if cell not in cells:
        raise ValueError(f"unknown cell {cell!r}")
    for section in cells.values():
        devices = {}
        for n, line in section.pop("rows"):
            part = _device(n, line, spectre, models, cells)
            key = part["id"] if spectre else part["id"].upper()
            if key in devices:
                raise ValueError(f"line {n}: duplicate instance {key}")
            part["id"] = key
            devices[key] = part
        section["instances"] = dict(sorted(devices.items()))
    requested = {s if spectre else s.upper() for s in expand}
    boundaries, visible, active = {}, {}, set()

    def visit(master, prefix, aliases):
        if master in active:
            raise ValueError(f"recursive expansion at {prefix}")
        active.add(master)
        for key, part in cells[master]["instances"].items():
            if len(visible) + len(boundaries) >= 20000:
                raise ValueError("select a smaller circuit view")
            path = prefix + key
            pins = {
                k: ("0" if net == "0" else aliases.get(net, prefix + net))
                for k, net in part["pins"].items()
            }
            item = dict(part, id=path, pins=pins)
            if part["kind"] == "cell":
                opened = path in requested
                boundaries[path] = dict(
                    model=part["model"], line=part["line"], pins=pins, expanded=opened
                )
                if opened:
                    requested.remove(path)
                    visit(part["model"], path + "/", pins)
                    continue
            visible[path] = item
        active.remove(master)

    visit(cell, "", {})
    if requested:
        raise ValueError(f"expand known parent cells first: {sorted(requested)}")
    return dict(
        schema="figfet.netlist/1",
        dialect=dialect,
        cell=cell,
        cells=cells,
        models=models,
        ignored=ignored,
        unresolved_directives=hazards,
        boundaries=boundaries,
        instances=visible,
        opaque=[k for k, d in visible.items() if d["kind"] == "opaque"],
    )


def read_netlist(path, dialect="spice", cell=None, expand=()):
    data = Path(path).read_bytes()
    return dict(
        parse(data.decode("utf-8-sig"), dialect, cell, expand),
        source_sha256=hashlib.sha256(data).hexdigest(),
    )


def draw(spec, view=None):
    from netlist_draw import compose

    return compose(spec, view)


def run(args):
    from verify_drawing import verify, extract
    from native_page import read_page
    from inspect_pptx import inspect, issues
    from print_audit import check_geometry

    targets = [p for p in (args.output, args.draw) if p]
    files = [p for p in (*targets, args.input, args.map, args.verify) if p]
    if len({p.resolve() for p in files}) != len(files) or any(
        p.exists() and q.exists() and p.samefile(q)
        for i, p in enumerate(files)
        for q in files[i + 1 :]
    ):
        raise ValueError("choose distinct source and output files")
    spec = read_netlist(args.input, args.dialect, args.cell, args.expand)
    review = None
    if args.map and not (args.draw or args.verify):
        raise ValueError("use --map with --draw or --verify")
    if args.draw or args.verify:
        view = json.loads(args.map.read_text(encoding="utf-8")) if args.map else None
        deck, pin_map = draw(spec, view)
        with tempfile.TemporaryDirectory() as work:
            master = Path(work) / "master.pptx"
            deck.save(master)
            size, marks = read_page(master)
            _, errors = extract(marks, pin_map)
            errors.extend(issues(inspect(master), native=True, clean=True))
            errors.extend(check_geometry(size, marks)[0])
            if errors:
                raise ValueError("readback failed: " + " | ".join(errors[:5]))
            if args.verify:
                review = verify(args.verify, master, pin_map)
            if args.draw:
                args.draw.parent.mkdir(parents=True, exist_ok=True)
                args.draw.write_bytes(master.read_bytes())
        spec["drawing"] = pin_map
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument(
        "output", type=Path, help="projected JSON, including drawing map when built"
    )
    parser.add_argument("--dialect", choices=["spice", "spectre"], default="spice")
    parser.add_argument("--cell")
    parser.add_argument("--expand", action="append", default=[], metavar="PATH")
    parser.add_argument("--map", type=Path, help="reviewed layout JSON")
    parser.add_argument("--draw", type=Path, metavar="NEW.pptx")
    parser.add_argument("--verify", type=Path, metavar="EDIT.pptx")
    args = parser.parse_args()
    try:
        review = run(args)
    except (OSError, KeyError, TypeError, ValueError, IndexError) as exc:
        parser.error(str(exc))
    if review:
        print(json.dumps(review, indent=2))
        return int(bool(review["electrical"] or review["review"]))


if __name__ == "__main__":
    raise SystemExit(main())
