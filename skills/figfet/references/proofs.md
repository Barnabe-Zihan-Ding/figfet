# Check the finished figure

Use a copy of the chosen revision. Keep the approved PPTX, PDF and independent pin or data table together. Run commands from the repository root. In a standalone installation set `S` to the absolute path of its `scripts` directory.

```sh
S=skills/figfet/scripts
python "$S/print_audit.py" build/ota.pptx --width-mm 177.8 --pdf build/ota.pdf
python "$S/compare_proofs.py" examples/ota.pdf build/ota.pdf build/change.png
```

For a standalone trace or schematic redraw use [the circuit proof](redraw.md). Its stricter checks for matched path and label colors, large headings and repeated explanatory rows apply to individual schematics. Use the general check below for multi-panel plates and plots.

## At print size

Read back the saved slide at its actual width. The device check uses [the house dimensions](style.md#device-sizes) and `scripts/print_profile.json`. It checks recognized device types, sizes, strokes, amplifier tip and polarity positions, source symbols and arrow geometry, plate pairs, and cathode bars. The existing MOS and rail checks also run. Keep the library object names so a source lead can be distinguished from a current source. A generic polygon, renamed object, screenshot or imported image still requires visual inspection. Compare source direction and input polarity with the circuit separately.

Use the actual manuscript width. Without a width, a 1008 pt editing page is placed at 504 pt and other pages use native size. The geometry reader resolves nested group offsets and scales. Use a single native FigFET slide with standard named primitives. Flatten unsupported group transforms in the generator before checking. Run `inspect_pptx.py --native --clean` as well.

- Review hard errors before export. These cover the 6.5 pt floor for explicit base type, English labels, selected named strokes, MOS geometry and lead extension, filled junctions and horizontal rails. For a supply, reserve at least 1.5 pt past the outer stems on **each** side. Use a longer overhang where space permits.
- Supply the matching PDF to check the interiors of selectable word boxes against each other and straight named conductors. Coordinates are printed points from the upper left. Poppler metrics approximate ink. Review findings at 3–4×. Grid lines, masking, rotated text and intentional overlays need judgment. The check does not recognize every curve, custom symbol or unnamed wire. `--strict` also fails on warnings.
- Print in grayscale and follow one branch through all panels. Match signs, the visible trace, the direct label and the caption. Inspect rails, no-dot crossings and scripts. A clean geometry report cannot establish polarity or stability.

For a standalone view exported by `--panel`, pass `--panel` to `print_audit.py` too. This mode checks relative device dimensions, using the median of named lengths or strokes to estimate panel scaling and the same stroke limits as the extractor. It still checks base type at placed size. A relative check cannot detect uniform rescaling of the whole library. Use the original full slide for absolute checks.

## Compare revisions

The reference stays fixed. The candidate must share its page size, origin and rotation. Poppler renders both PDFs at 144 dpi by default, equivalent to 288 dpi when a two-times editing page is printed at half size. The default channel tolerance is 8 out of 255. Use `--strict --tolerance 0` only on a controlled renderer and font set.

Read blue as removed ink, red as added ink and orange as other pixel changes, including recoloring. Shared ink appears gray. The report gives the changed pixel count, bounding rectangle and ink intersection over union. A color change can leave the last number at 1. Review the actual differences. Never slide the images into alignment or replace a master just to pass a check.

## Reproduce the masters

```sh
python "$S/studio.py" build --only symbols
python "$S/print_audit.py" build/symbols.pptx --plate symbols
python "$S/render.py" --check --proof-px 880 build/symbols.pptx
python "$S/compare_proofs.py" examples/symbols.pdf build/symbols.pdf build/diff.png --plate symbols
```

Repeat with `notation` for the line hierarchy. The masters contain 24 symbol groups and two annotation groups from FigFET v2.0.0. The independent current source was recalibrated for v2.4.4. For an explicitly enlarged component keep the standard master and the [local verification report](focus.md) together. `print_profile.json` pins both approved files and the visible geometry and style of each native group. A rebuild never writes the profile. A deliberate redesign needs a reviewed change to both the master and its fingerprints. Serialize each page with the pinned python-pptx version.

[Yu et al.](https://doi.org/10.1109/JSSC.2026.3749176) use paired wire and device strokes of about 0.658/1.187, 0.814/1.468 and 0.817/1.473 pt in Figs. 2–4. FigFET uses 0.75/1.35 pt. The [style guide](style.md) separates vector measurements from raster estimates. [Analog Canvas's visual contract](https://github.com/cascode-ai/analog-canvas/blob/main/docs/specs/razavi-visual-contract.md#pixel-fidelity) and [test matrix](https://github.com/cascode-ai/analog-canvas/blob/main/docs/testing/contract-matrix.md) inspired the separation of geometry, pixel and connectivity checks. The code and plates here are specific to FigFET.
