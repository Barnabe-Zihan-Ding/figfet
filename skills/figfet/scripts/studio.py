#!/usr/bin/env python3
"""Generate native PPTX templates. Use a fresh directory to preserve edits."""

import argparse
from pathlib import Path
from results import demo
from ldo_nodes import ldo_nodes, ldo_spec, DEVICES, EVENTS, NODES
from charge import charge
from design_map import design_map
from scope_view import scope_view
from matching import matching
from chopper import chopper
from section_view import section_view
from notation import notation
from interlock import interlock
from filter_response import filter_response
from variation import variation
from mdac import mdac
from budget import budget, table
from comparator import comparator, comparator_spec
from amplifier import amplifier, amplifier_spec
from performance import performance
from settling import settling
from symbols import symbol_sheet, finish_deck
from converters import sar, pipeline
from analog import ota
import json
from power import buck, ldo, hybrid
from draw_examples import build

from adc_system import adc_system
from pll import pll
from quadrature import quadrature
from interleaved import interleaved
from link import link
from imager import imager
from register import register

from ns_sar import ns_sar
from class_ab import class_ab
from vco import vco
from multiphase import multiphase
from sram import sram
from mixer import mixer
from shifter import shifter
from bandgap import bandgap

STUDIES = {"mixer": mixer, "shifter": shifter, "bandgap": bandgap}

BUILDERS = {
    **STUDIES,
    "ns_sar": ns_sar,
    "class_ab": class_ab,
    "vco": vco,
    "multiphase": multiphase,
    "sram": sram,
    "adc_system": adc_system,
    "pll": pll,
    "quadrature": quadrature,
    "interleaved": interleaved,
    "link": link,
    "imager": imager,
    "register": register,
    "comparator": comparator,
    "ldo_nodes": ldo_nodes,
    "charge": charge,
    "design_map": design_map,
    "scope": scope_view,
    "matching": matching,
    "chopper": chopper,
    "section": section_view,
    "filter": filter_response,
    "notation": notation,
    "interlock": interlock,
    "budget": budget,
    "mdac": mdac,
    "variation": variation,
    "amplifier": amplifier,
    "performance": performance,
    "settling": settling,
    "hybrid": hybrid,
    "pipeline": pipeline,
    "sar": sar,
    "buck": buck,
    "ldo": ldo,
    "symbols": symbol_sheet,
}


def generate(folder, keys, *, ldo_options=None):
    folder.mkdir(parents=True, exist_ok=True)
    for key in keys:
        if key == "losses":
            demo(folder)
        elif key in ("pair", "sampler"):
            build(key, folder)
        elif key == "ota" or key in STUDIES:
            deck, spec = (ota if key == "ota" else STUDIES[key])()
            finish_deck(deck).save(folder / f"{key}.pptx")
            (folder / f"{key}.json").write_text(
                json.dumps(spec, indent=2) + "\n", encoding="utf-8"
            )
        else:
            options = (ldo_options or {}) if key == "ldo_nodes" else {}
            finish_deck(BUILDERS[key](**options)).save(folder / (key + ".pptx"))
            if key == "budget":
                table(folder)
            checks = {
                "comparator": comparator_spec,
                "amplifier": amplifier_spec,
                "ldo_nodes": lambda: ldo_spec(
                    options.get("device", "pmos"), options.get("single", False)
                ),
            }
            if key in checks:
                spec = checks[key]()
                (folder / (key + ".json")).write_text(
                    json.dumps(spec, indent=2) + "\n", encoding="utf-8"
                )


CATEGORIES = {
    "converters": (
        "ns_sar",
        "adc_system",
        "comparator",
        "sar",
        "pipeline",
        "mdac",
        "sampler",
        "charge",
    ),
    "analog": (
        "vco",
        "class_ab",
        "mixer",
        "bandgap",
        "pll",
        "quadrature",
        "amplifier",
        "filter",
        "chopper",
        "ota",
        "pair",
    ),
    "power": ("multiphase", "interleaved", "hybrid", "buck", "interlock", "ldo", "ldo_nodes"),
    "results": (
        "link",
        "performance",
        "scope",
        "settling",
        "variation",
        "design_map",
        "losses",
        "budget",
    ),
    "physical": ("imager", "section", "matching"),
    "library": ("sram", "shifter", "register", "symbols", "notation"),
}
ALL = [key for section in CATEGORIES.values() for key in section]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?")
    pick = parser.add_mutually_exclusive_group()
    pick.add_argument("--only", choices=ALL)
    pick.add_argument("--category", choices=CATEGORIES)
    pick.add_argument("--list", action="store_true", help="list examples by category and exit")
    adjust = parser.add_argument_group("Node waveforms for --only ldo_nodes")
    adjust.add_argument("--device", choices=DEVICES, help="direct gate drive, default pmos")
    adjust.add_argument(
        "--event", choices=EVENTS, help="default pulse, apply for rising load only"
    )
    adjust.add_argument(
        "--nodes",
        choices=(*NODES, "none"),
        nargs="+",
        help="select in-circuit traces, default all",
    )
    adjust.add_argument(
        "--single", action="store_true", help="reflow at 88.9 mm instead of 177.8 mm"
    )
    adjust.add_argument("--no-flow", action="store_true", help="omit the two signal-path overlays")
    parser.add_argument(
        "--variants",
        action="store_true",
        help="three editable options for --only ldo_nodes or performance",
    )
    parser.add_argument(
        "--render", action="store_true", help="also export PDF and PNG with --variants or --panel"
    )
    parser.add_argument("--panel", help="one letter, b,d, all or list for the selected example")
    parser.add_argument(
        "--columns",
        choices=("single", "double", "both"),
        help="standalone panel width, default single",
    )
    parser.add_argument("--keep-letter", action="store_true", help="keep parent panel letters")
    args = parser.parse_args()
    if args.panel:
        if not args.only or (args.output is None and args.panel != "list") or args.variants:
            parser.error(
                "use --only NAME with --panel and an output directory, separate from --variants"
            )
        if any((args.nodes, args.device, args.event, args.no_flow, args.single)):
            parser.error("Use --columns single or double for the standard panel drawings")
        from panels import from_builder

        try:
            from_builder(
                args.only,
                args.output,
                args.panel,
                args.columns or "single",
                args.render,
                args.keep_letter,
            )
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        raise SystemExit(0)
    if args.columns or args.keep_letter:
        parser.error("specify --panel to select individual views")

    if args.variants and args.only not in ("ldo_nodes", "performance"):
        parser.error("built-in variants support --only ldo_nodes or --only performance")
    if args.render and not args.variants:
        parser.error("use --render with --variants, or use render.py to export existing decks")
    custom = any([args.device, args.event, args.nodes, args.single, args.no_flow])
    if custom and args.only != "ldo_nodes":
        parser.error("load, gate and layout options require --only ldo_nodes")
    if args.nodes and "none" in args.nodes and len(args.nodes) > 1:
        parser.error("use none alone to suppress all traces")
    if args.list:
        for title, items in CATEGORIES.items():
            print(title.ljust(14) + "  ".join(items))
    elif args.output is None:
        parser.error("provide a fresh output directory")
    else:
        opts = dict(
            device=args.device or "pmos",
            event=args.event or "pulse",
            nodes=[] if args.nodes == ["none"] else args.nodes,
            single=args.single,
            flow=not args.no_flow,
        )
        if args.variants:
            from options import save_options

            try:
                if args.only == "ldo_nodes":
                    from ldo_nodes import ldo_options

                    items, maps = ldo_options(**opts)
                else:
                    from adc_options import adc_options

                    items, maps = adc_options(), None
                save_options(args.output, args.only, items, maps=maps, proofs=args.render)
            except (ValueError, OSError) as exc:
                parser.error(str(exc))
            raise SystemExit(0)
        generate(
            args.output,
            [args.only] if args.only else CATEGORIES.get(args.category, ALL),
            ldo_options=opts,
        )
