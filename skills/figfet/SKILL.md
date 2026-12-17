---
name: figfet
description: Draw, redraw or review IEEE-style figures for analog, mixed-signal, power, RF and digital IC papers from paper figures, screenshots, PDF pages, plain-language requests, SPICE and Spectre netlists, CSV or TSV simulation records and manuscript claims. Use for schematics, imager readout, high-speed links, node waveforms, timing diagrams, ADC decisions, error-feedback SARs, LC oscillators, Gilbert mixers, bandgap references, level shifters, Class-AB OTAs, 6T SRAM, interleaved converters, PLLs, CMOS transmission gates, LDO feedback, converter phases, performance plots and editable grouped PowerPoint figures with vector PDF export. Extract or reflow individual panels at one- or two-column width. Enlarge a named device or branch on request.
license: MIT
---

# FigFET · IC paper figures

Start from the paper's claim and the electrical connections. Discuss the work in the user's language. **All visible figure text must be English**, including phase names, headings, legends, callouts, axes, insets, comparisons and option titles. Translate labels supplied in other languages into concise technical English. Preserve conventional variables, Greek symbols, units and subscripts. Review raster and outlined text visually too.

## Redraw a supplied circuit first

When asked to redraw, improve or adapt a paper schematic, screenshot or PDF, follow [the redraw workflow](references/redraw.md) **before sketching**. The input gives visible connections and notation. Use FigFET styling unless the author explicitly names another style target. Never inherit the source screenshot's RGB values, page chrome or spacing by accident.

- Build a visible pin table and a fresh grouped schematic with `scripts/symbols.py`. Import `INK, BLUE, RED, ORANGE` from `colors.py`. For opposite actions use red `#EE0000` and blue `#0000FF` on the paths and their direct labels. Keep ordinary connections black.
- Allocate room by branch count. Align device rows and the dominant path, then route the returns. Check ordinary elbows for stray dots. When two terminals almost share a row, try aligning them before taking the wire outside the device bank. Omit stage banners, horizontal dividers and running explanations above or below a standalone circuit. Put prose in the caption outside the artwork.
- **Run** `python "$S/render.py" --circuit --width-mm 177.8 --paths opposed --proof-px 880 build/figure.pptx` for that two-column comparison. Set `S` to this skill's scripts directory. Choose the actual width and path roles from the guide. Correct failed checks in the source. Inspect the proof and trace the circuit separately before delivery.

## Interpret the brief

When the author describes a circuit, a phenomenon or a desired explanation in their own words, infer the figure type from the question the reader must answer. Use [the decision guide and node waveforms](references/briefs.md). Do not ask the author to choose a template, name a script or design the layout. Honor explicit constraints, including revised instructions and omissions.

- For **what connects where**, prioritize the electrical topology. For **what changes and why**, attach a few correlated miniature traces to the actual nodes. For **when a state changes**, use phase snapshots or synchronized timing. For **how much**, use calibrated data and a quantitative plot.
- If the user requests a figure, make it. Use the examples as building blocks. Adapt the topology, polarity, events, labels and meaningful details even if this requires a new generator. If they ask which figures to include, make recommendations tied to their claims without silently editing the manuscript.
- Before delivery, compare the actual drawing against the request. Confirm the right nodes, event signs, excluded elements, units, evidence level and physical width. In particular, an illustrative pulse cannot support an absolute performance claim.

## Use the approved device sizes

Before layout read [the placed dimensions](references/style.md#device-sizes) and import the corresponding primitives from `scripts/symbols.py`. This applies to new work, netlists and redraws. Use the same library for a small inset and for the main schematic. Preserve device names, orientation, terminal anchors, stroke weights and proportions. Fit the surrounding layout to the symbol. Never flatten a triangle, shrink a source, detach a polarity mark or squeeze a repeated channel to fill a gap. If the author has supplied a different device convention, follow that convention consistently and disclose the exception. For a missing symbol, obtain a device reference before drawing it.

Check the actual slide with `print_audit.py` at its placement width and inspect the PDF. Fix a mismatch in the generator. Keep the masters and tolerances fixed. A sense amplifier uses `amp` with the same 34 × 36 pt outline and ±9 pt input offsets as the OTA. Use `source` for a current source (13.5 pt diameter, 1.35 pt ring, 0.75 pt arrow shaft), voltage source (20 pt diameter) or controlled source (20 × 20 pt diamond). Keep a vertical stem between a shared return and the ground bar. Draw current arrows down unless the circuit requires a different direction.

## Adapt a detail only on request

Keep the standard sizes unless the author asks for a change. Scope each request to the named object, panel or set. Distinguish visual enlargement from a change in W/L, multiplicity, component value or gain. Preserve the electrical specification, signs, branch mapping, text hierarchy, color roles and the approved master.

- For a larger symbol in the same figure, keep its aspect ratio. For one grouped vertical three-terminal MOS use `scripts/emphasize_mos.py` as described in [the detail guide](references/focus.md). Reserve the extra clearance first. Reconnect all affected leads, keeping their remote endpoints and intervening junctions on the original nets. Keep unrelated marks at print scale. For other requests such as moving a label, modify only the requested properties and the minimum surrounding routing.
- For a separate enlargement, use [the detail guide](references/focus.md) and `scripts/focus_device.py`. Keep enough context to identify terminals. If a requested change would obscure a net or crowd the type, reflow the affected branch or offer a separate detail. Never relax global limits, hide collisions with a patch or silently change the circuit.
- Inspect the new proof at placement and zoom. Compare terminal connections, typography and adjacent paths against the original. Verify repeated panels and the exported widths. Report any exception and what changed.

## Give each figure one job

- **System or circuit.** Show the implementation, physical branches, decision points and feedback paths. Keep local waveform cues only where they explain a node. For a dense implementation, see [the two-phase example](references/briefs.md#draw-a-complete-system).
- **Small-signal model.** Give the linearized circuit its own figure. Keep the bias point, port names and signs consistent with the implementation. Include only the terms needed for the specific derivation.
- **Performance.** Use a separate figure with calibrated axes. Put each line or marker sample **and its matching text inside the plot box**. Reserve empty space clear of curves, markers, leaders and numerical annotations. Keep tick labels, axis titles and panel letters outside. Use [the plot rules](references/results.md#grids-and-keys) and `scripts/plot_grid.py` for quantitative plots. Keep event guides and oscilloscope scales specific to their data.
- Draw the requested views only. For a paper, deliver separate editable files with independent crops. Restart lettering at (a) for each multi-panel figure and omit it for a single view. Combine across these roles when the author asks. A montage for review may accompany the independent files. Gallery layouts do not override this default.

## Use the author's files

- With **unknown plot intent**, inspect the files first. Use [36 engineering questions](references/questions.md) to propose the smallest useful set of panels and say what would need another run. Distinguish a single observation, a matched change and coverage over a sweep. Calculate from every valid sample. Keep incomplete runs visible in the record.
- With **CSV or TSV**, use the [measurement workflow](references/measurements.md). Inspect the headers with `publish.py` and bind the chosen quantities, units, provenance and conditions before generating the plot, metrics and caption. Compare matched runs only when the declared changing factor is isolated. For a single continuous SSB spectrum, use the requested offset limits and band shares of variance to locate dominant contributors. Only report RMS time jitter with a confirmed carrier. For the two parameterized reference circuits use [study refresh](references/adapt.md).
- With **SPICE or Spectre**, read [structural import and projections](references/netlist.md). Never pass an arbitrary deck to a solver on import. Follow unknown wrappers to their definitions or preserve opaque interfaces. Verify the actual output, including a deliberately omitted branch or collapsed boundary, against the source.

- With **several files or an edited plot**, use [record selection and revision](references/revisions.md). Run `plan.py` to list matched pairs and exclusions. Preserve the old folder. With `revise.py` recompute changed measurements, transfer supported edits and stop on conflicts. Use `paper_values.py` to bind repeated numbers in a separate caption or table draft. When a circuit changes, [compare source revisions and full/detail labels](references/circuit_review.md) and explicitly identify dependent results.

## Extract an individual panel

When asked for a particular subfigure, including a description such as “the tuning curves only”, start from the chosen revision. Follow [the panel guide](references/panels.md). Keep shared references, complete nets and matching data. Use `--panel list`, then select one letter, several or all. Deliver the requested column width. When unspecified, show both. Recompose wide views at the smaller width and preserve the original. Standalone native pages use 1:1 print dimensions.

## Offer alternatives

For an open-ended new design where layout matters, or when the author asks for versions, deliver the requested count together. Default to **three** when unspecified. Respect one-figure requests, minor corrections and chosen layouts. Vary composition and reading order while keeping connections, evidence, signs, event, notation, required annotations and print width fixed. Color swaps do not count. For named presets and custom review sheets see [the workflow](references/briefs.md).

Render every candidate, inspect it and give a common-scale A/B/C preview with the separate editable files. Keep review letters out of the clean figures. Recommend one in a short sentence and let the author select by letter. Once chosen, refine only that candidate.

## Pick the right starting point

- For a new drawing, use the closest **functional** example from [the template guide](references/templates.md). Adapt its source in a working directory. Draw the actual circuit even when no template fits. Give the requested files, not only a plan or Python.
- For any design or revision read [the print style and symbols](references/style.md). When the user names a separate visual reference, inspect the relevant figure **and surrounding figures** at column size and enlarged. Record type, strokes, phase notation, use of color, port styles and what is deferred to detail panels. A recent approved figure from the same paper takes precedence over generic defaults. A style reference alone supplies no connectivity or data. Keep it distinct from the figure being reconstructed.
- For transistor schematics, power stages, converters, control logic or timing read [circuit checks](references/circuits.md). For plots, measurements and layout read [results](references/results.md).
- For editable delivery, verification, tool limits and environment setup see [the build guide](references/templates.md). Run scripts relative to this skill (or use their absolute paths). Write into a fresh project folder, never the installed directory.
- For flow arrows, pass/fail comparisons, phase shading and mirrored devices use [the annotation recipes](references/annotations.md). Choose from the six categories with `python3 scripts/studio.py --list`. Use the shape library and the closest electrical example together. Reuse the reference’s visual hierarchy on the new problem. Keep its specific composition, artwork and values out of public examples.

## Construct the figure

1. Establish the one question the figure answers. Check the manuscript's actual inclusion width and adjacent figures. If unknown, start at 88.9 or 177.8 mm and state the assumption. Read the netlist, tables, equations, phase schedule or data as appropriate. Do not reuse labels or results from sample decks.
2. Map figure IDs to instances, visible pin names and corresponding local views. Keep a short table of what connects in each phase. Check the output sign by perturbing one input. Resolve discrepancies using the technical source. Flag a consequential ambiguity that remains after inspection.
3. Choose colors by meaning. Default to red and blue for opposites or before/after, orange and blue for coordinated energy paths or samples, and black with selective blue for a single mechanism. Match each arrow to its waveform and direct label. Draw the dominant path first. Reserve corridors for bias, clocks and feedback before adding labels. Show a mechanism once in full. Keep consequential boundaries on the overview when moving internals into a local panel. Use functional silhouettes, aligned ports and compact white space. Avoid line hops, broken frames and labels that cover wires. Extend each MOS gate with at least 6 pt of straight external wire at print scale before a bend, junction or named port. A label alone leaves the gate unconnected. For a CMOS transmission gate (TG), use the four-terminal star in `symbols.tg` with two intersecting triangles, explicit complementary control wires and one PMOS bubble. Use `tg_devices` for a transistor detail and `switch` for an unspecified switch. Inspect the leads after export.
4. For differential blocks, feedback and crowded wiring use [placement, routing and edited-slide checks](references/routing.md). Choose a mirror axis, keep device footprints clear, route with the fewest bends, and reserve label boxes. Reopen the actual PPTX. For mapped slides run `verify_drawing.py` against a separate approved revision. A clean JSON file alone cannot clear an edited drawing.
5. For design alternatives change the reading order or abstraction level while preserving the circuit and data. Compare at equal **physical width**. Once the user selects a layout, preserve its good decisions and edit the requested scope. For a whole paper use one shared style and device dictionary.
6. Build grouped native primitives by default for editable schematics. Generate the PDF from the same geometry. Keep real traces reproducible from source values. Match panel letters, variable case, units and numerical claims to captions, tables and text.
7. Inspect every new render at the final column width and at 3–4×. Trace each path, including returns, against the source. Inspect type baselines, ports, line joins, overlaps, edge clipping and available white space. Fix source and re-export. Distinguish script checks from actual visual and electrical review.
8. Follow [the proof checks](references/proofs.md). Run `print_audit.py` on native FigFET figures with the actual width and matching PDF. Review reported overlaps against the image. For revisions compare both proofs at a fixed origin. Preserve the approved masters.

## Hand off

For a new figure with no other requested format, provide a grouped PPTX, a tight vector PDF and an inline PNG. Keep the generator and relevant pin or data mapping reproducible. Report the main design decision, source assumptions, exact checks run and remaining limitations briefly. Preserve previously approved or published files unless replacement is requested. No external upload is implied.

Use Python 3.9+ and `python-pptx==1.0.2`. Run this example from the project directory, setting `FIGFET` to the installed skill folder or the copy in a repository checkout.

```sh
FIGFET="${FIGFET:-$PWD/skills/figfet}"
python3 "$FIGFET/scripts/studio.py" build --only ota
python3 "$FIGFET/scripts/check_wiring.py" build/ota.json
python3 "$FIGFET/scripts/verify_drawing.py" build/ota.pptx --example ota
python3 "$FIGFET/scripts/inspect_pptx.py" build/ota.pptx --native --clean --width-mm 177.8
python3 "$FIGFET/scripts/render.py" --check --proof-px 880 build/ota.pptx
```

Rendering additionally needs LibreOffice and Poppler. Use `--check` for fully vector, single-page figures. Omit that flag for photographs. Preserve original images, captions and aspect ratios. For a review-only request, report specific panel, node, connection or plot issues without regenerating unrelated figures.
