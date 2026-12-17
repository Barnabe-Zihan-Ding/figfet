# Local changes on request

Default to the placed sizes in [the style guide](style.md). When an author asks for a different device size or another local change, identify the target in the latest approved revision. Preserve independent styles and repeated panels. Follow a request to change only one occurrence literally. Apply a figure-wide change only when the author gives it that scope. Check that visual emphasis cannot be misread as a device ratio or modified parameter.

## Enlarge a MOS within the full schematic

> Make M1 in the mixer 15% larger. Leave M2, the bias current, lettering and line weights alone.

```sh
S=skills/figfet/scripts
python "$S/focus_device.py" examples/mixer.pptx --list
python "$S/emphasize_mos.py" examples/mixer.pptx build/mixer-emphasis --group M1 --scale 1.15 --render
```

This writes a complete editable copy, `emphasis.pptx`, a terminal report in `emphasis.json` and rendered proofs. It keeps the original label size, wire weights, other devices and the remote endpoints of the three leads. Inspect the original at placement first. The special check compares the selected MOS to the library, reads back the change, checks its surroundings and verifies the three connections. A standard-size audit still flags the intentional size exception on the copy. Keep the report with that copy and retain the original.

The automatic edit supports a single native group containing a standard upright three-terminal MOS with three unambiguous outward straight leads. Use one explicit scale greater than 1 and at most 1.35. Keep at least 6 pt of gate lead to the nearest connection, including any intervening junction or port. The available space can impose a lower limit. If it fails, correct the source layout or offer an inset. Never suppress the failure by editing the size profile. For a different symbol, larger change, mirrored pair or branch movement, edit the generator and repeat the placement and connectivity checks. Compare signs, dot locations, port names, relative sizes and paths against the source. For a label-only change, leave the device geometry intact.

## Export a separate enlarged detail

Use this workflow only when the author requests emphasis on a named device or branch. Keep the original at its approved size. If the author wants an in-place revision and the surrounding space is inadequate, offer this separate detail or reflow the original from source. Never stretch a symbol to fit.

Use a trusted, single-slide, unrotated FigFET schematic. Inspect the hierarchy first. Supply the requested enlargement as one multiplier relative to the **placed** artwork. The scale applies equally to geometry, conductors, outline widths, arrows and type. The crop keeps at least 4 pt around the ink and respects the minimum PowerPoint page size.

```sh
S=skills/figfet/scripts
python "$S/focus_device.py" examples/mixer.pptx --list
python "$S/focus_device.py" examples/mixer.pptx build/m1 --group M1 --scale 1.5 --render
```

Select a unique, case-sensitive group name or the quoted identifier returned by `--list`, for example `--group '#4'`. Use `--width-mm` to specify the original placement width for a nonstandard working scale. The default recognizes the gallery's 1008 pt working sheets at 177.8 mm and uses actual size for ordinary paper exports.

Keep the nearest functional group when a single object would lose its reference, control, source or return. Repeat `--context` for additional groups. Verify that the selected groups cover every connection needed to understand the requested detail.

```sh
python "$S/focus_device.py" research/figures/current_mode.pptx build/bridge \
  --group 'Bootstrap and synchronous bridge 1' --scale 1.5 --render
```

The new folder contains a grouped `detail.pptx` and a `detail.json` with source and output hashes, scale, page dimensions, selected paths, omitted object count and retained terminal leads. Rendering also writes vector PDF and PNG proofs. The script checks the full source at placement, validates selected native marks after scaling and rejects missing MOS gate wires and dangling PowerPoint connector references.

For a pair, include the group that connects the two devices. The extractor checks explicit endpoints and dots on recognized orthogonal wiring. It stops when an intervening connection would disappear. A plain crossing leaves nets separate. When extracting only MOS devices with a separate wiring group, the exporter drops disconnected wiring islands from that extra group and lists their native IDs in `omitted_context_wires_and_dots`. Review the open ends of the remaining branches. This trimming does not apply to mixed device groups.

```sh
python "$S/focus_device.py" examples/pair.pptx build/pair --group M1 --context M2 --context Conductors --scale 1.5 --render
```

**Treat this as an inset.** The script retains up to 8 original points of straight wire at recognized external MOS, source and capacitor terminals. It never extrapolates a missing wire. Other external branches can end at the group boundary. Review all boundaries against the original, including junctions, named nets and supplies. If the detail is ambiguous, select more context or redraw with explicit ports. Keep the master available beside it. These geometry checks cannot prove the electrical function of a partial circuit.
