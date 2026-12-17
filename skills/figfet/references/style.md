# Print style and symbol geometry

Work at the **included size**. A 504 pt canvas occupies 177.8 mm at print. The studio gallery uses a 2× PowerPoint editing scale, so the 355.6 mm page should be placed at half width. For one column, rearrange onto 252 pt rather than shrinking an entire two-column figure. Recalculate when the journal uses different dimensions.

The standalone current-mode system, OTA and track-and-hold paper figures use their actual page dimensions. Check page width before scaling a file. Keep circuit, model and performance views independently placeable. Place keys and line samples together inside the axes, with the tick values and axis titles outside.

## How to learn a reference

Use this section for a designated style target. For a drawing supplied as technical content, follow [the redraw workflow](redraw.md) and use the palette below. The mere presence of a figure in a brief does not select its colors or layout.

1. Compare a system overview, a crowded implementation, a local detail and a plot. Read each at the target width, then enlarge transistor terminals, port markers, subscripts, captions and crossings. Measure separately for these uses.
2. For vector PDF take strokes, fills, embedded text, and scale from the placed figure. Do not sample citation links, anti-aliased edge pixels or the bounding box of an outlined glyph. For a bitmap use the actual placed width in points divided by native pixel width. Measure runs across several straight sections. Inspect solid interiors for color and use the vector palette of adjacent figures to resolve compression artifacts.
3. Learn the information hierarchy. Write down what is black, what earns color and what the designer omitted. A topology drawing, power breakdown and die photograph have different color jobs. Never transfer identifiers, photos or measured claims from a style reference.

The defaults below were calibrated against multiple figures of [Yu et al., shared-ladder hybrid converter](https://doi.org/10.1109/JSSC.2026.3749176), especially Figs. 2–5, 7, 11–15 and 21–23. These are working dimensions for redraws, not publisher requirements. Fig. 12 is embedded as a JPEG, so its font and geometry are estimates. Figs. 2–5 contain vector color and stroke information. The MOS conventions also follow [Razavi, EE215A, handout 2, slide 3](https://www.seas.ucla.edu/brweb/teaching/215A_F2014/MOSPhysics.pdf).

## Color by meaning

Use `scripts/palette.json` for RGB values. `vector` holds colors read from vector objects. `raster_samples` stores approximate representative tones. Never let a photo, scope trace, or JPEG fringe change the ink on a schematic.

| What needs separating | Use together | Keep quiet |
|---|---|---|
| System or transistor overview | #000000 structure, #0000FF one functional path or a linked set of taps | Supplies, ordinary wires, all other devices and module outlines stay black on white. |
| Two concurrent currents or successive energy paths | #EA700D charge or first path, #0000FF drive or second path | Match arrow, quantity and slope. Use a single color in each phase when sufficient. |
| Baseline and proposed, or opposing behavior | #EE0000 and #0000FF | Match marker and direct label. Use different shapes or line styles in grayscale. |
| Three-way comparison | #7F7F7F baseline, #EA700D intermediate, #0000FF highlighted | Keep this order in the key, bars and nearby plots. |
| Operating phases and clocks | Invariant devices black, #BFBFBF inactive, #D8D8D8 optional phase tag. For three clocks use orange/red/blue. | Phase and scheme are separate variables. Use line type for one if both occur together. |
| Cancellation or verified equality | #00B050 for one short result, when justified | Avoid a third accent for ordinary labels. |
| Stacked component losses | Bottom up #FDC003, #5A9BD3, #A5A5A5, #EE7D2F, #4473C3 | See Fig. 11. Stack hues encode components, category names encode modes. Preserve the physical total. |
| Multiple bias points | Orange, violet, deep red in `operating_points`, with distinct markers | See Figs. 21–23. Never recycle the full sweep palette for circuit wires. |
| Hardware and die | Green #007346, darker #005032, gold #B98C00 on an illustrative PCB | No recoloring of measured micrographs. Frame dimensions and functional labels for contrast. |

Prefer black for text. If a colored line already carries the comparison, color only its identifier or closest numerical callout. Use a neutral guide behind data. Keep white gaps between neighboring signals uniform. Omit card backgrounds, bevels, shadows, decorative fills and line-jump humps.

### Choose a pair before drawing

Write down what the reader compares. In the shared-ladder paper, Figs. 4 and 5 use orange for the switched-capacitor stage and red and blue for the two output cells and their controls. Fig. 6 repeats those colors at the marked operating points. Fig. 7 connects opposing paths to a green cancellation result, and Fig. 12 uses mostly black with selective blue annotations. Carry each comparison across all related panels.

- **Opposing directions or conditions.** Pair red `#EE0000` with blue `#0000FF` for sourcing and sinking, opposite tank voltages, write and read, image and desired tones, or the original and compensated response. Assign each color once. Match the port, path arrow, trace and nearest value. Red can identify a normal sourcing current.
- **Parallel energy paths or sequential samples.** Pair orange `#EA700D` and blue for the reset and signal samples. For a shared switched-capacitor front end with two legs, keep the front end orange and follow the red and blue legs through clocks and currents. If a panel compares schemes as well, use a line style for the second variable. Avoid giving one color two meanings within a signal chain.
- **A single mechanism.** Keep the circuit black and the tracked path blue. Introduce red when the reader needs to locate an opposing action, residual or failure. Use arrow weight to separate signal and current, leaving the supply rail black.
- **Proof at publication width.** Cover the legend and follow one quantity across views. Check again in grayscale using direct labels, dashes, squares or circles. Keep red fills small enough for the trace to remain visible. Use `palette.json` and respect the author's approved color assignments.

## Device sizes

Use the reviewed symbol plate and the dimensions below for new work. These are FigFET house dimensions in points at placement. Compare the symbol at its intended width in the paper, including free space for leads and labels. Keep the standard pin names and drawing roles in the generated slide.

| Part | Geometry at placement |
|---|---|
| Main figure type | Arial Bold, upright, 7.65 pt. Ticks about 7.1 pt. Panel titles 8.2 pt. Subscripts about 5.15 pt. Use the same scale in a series. |
| Conductors and frames | 0.75 pt core wires, 0.82 pt port rings, 0.9 pt blocks. For lighter or denser panels use 0.66–0.82 pt wires. |
| Devices | 1.35 pt channel, gate, plate or coil. 1.17 pt resistor. 1.30 pt ground strokes. 1.45 pt supply rail. Maintain roughly 1.8× over core wire. |
| MOS | Channel 20.4 pt, gate 13.6 pt, gap 3.5 pt, lead separation 13.6 pt. Source triangle 5.3 × 3.6 pt. Connection anchors at ±8 pt along the vertical axis and 15 pt toward the gate. |
| Contact and phase switch | Solid junction ~3.4 pt outside diameter, open contact ring ~3.9 pt. Contacts 16 pt apart. Open blade lifts 8 pt. |
| R, C, L | R uses a 16 × 6.7 pt active zigzag with 5 pt leads. Use `cap` or `grid_cap` for 10 pt plates at 5.2 pt center separation. `power_cap` uses 9 pt plates at 4 pt separation in the compact power implementation. L uses four loop turns in a 32 pt lead span. |
| Independent current source | Use `source` with a 13.5 pt centerline diameter, 1.35 pt ring and 3.25 pt leads to anchors at ±10 pt. Center the 10 pt downward arrow with a 0.75 pt shaft and a 3.8 × 5.4 pt head. |
| Voltage and controlled sources | Voltage circle Ø20 pt, stroke 0.82 pt. Dependent diamond 20 × 20 pt, stroke 0.84 pt. Voltage signs at ±4 pt. Controlled current arrow 12.8 pt with 1.05 pt shaft. |
| Linear and decision stages | `amp` and `comparator_symbol` use a 1.27 pt outline. Start at the input edge. Both ports meet that edge 9 pt from center, and the tip is 34 pt away on the centerline. For a return path pass `side=-1`. Keep the decision step inside a comparator. |
| Logic output | `logic_driver` draws a 15 × 18 pt power gate driver with 1.35 pt outline. The register inverter uses 19 × 22 pt, a 1.22 pt outline and an inversion bubble. Route the bootstrap to the returned supply pins. |
| Diode | `diode` uses a 12 pt base and 10 pt axial length, a 0.95 pt outline and a 12 pt cathode bar at 1.2 pt. Use `horizontal=True` for a right-facing diode. |
| Graph | Use [major and minor grids](results.md#grids-and-keys) of 0.48 and 0.33 pt, a 0.96 pt box, 0.9–1.2 pt active traces and guides near 0.55 pt. Limit markers to sampled points. |

For a dense channel, reserve the complete footprint before connecting the wires. Reposition neighbors, lengthen the return lane or move a local detail to its own figure. Netlist pins can remain on their routing grid by extending the leads up to the catalog plates. Do not change the plate gap. For an explicit exception follow [the detail guide](focus.md). Draw a shared return above the ground bar, with a filled tee and a short vertical stem, typically 6–8 pt. A single lead can end directly on its own ground.

The independent current source follows Fig. 12 of the shared-ladder paper. Its 2639-pixel image spans about 510.8 pt. The circular centerline spans roughly 70 pixels and the outline about 7 pixels. Keep these estimates separate from the other source symbols. The sense amplifier uses the full 34 × 36 pt triangle. The upright orientation rotates both the outline and its input marks.

Use English throughout the artwork. Translate user-supplied labels, even inside tiny waveforms and review sheets. Preserve symbols, units and proper identifiers. Run the label and PDF checks, then read the English in context. Script detection cannot distinguish every language written in Latin characters or read outlined text.

Treat letter case as data. Follow the manuscript for large- versus small-signal names. Use base + true lowered run, including the sign in the suffix when appropriate (e.g. `sub("V","IN−")`). Use Φ with S and A as subscripts for sampling and amplification when those are the phase names. Use uppercase D/G/S/B for terminal keys. Use real minus, ±, ×, µ, Ω and a space before units. Keep acronyms upright. Never type a visible underscore or flatten an equation into an image to fake continuity.

## Routing and omission

For a star TG, place each triangle tip 9 pt from center and its base 4.5 pt across the centerline. Use a 6.75 pt half-height, 1.17 pt outlines, 0.75 pt leads and a 2.1 pt radius PMOS inversion bubble. Keep single transistors and generic switches distinct.

Run a solid conductor outward from every MOS gate plate. Extend it at least 6 pt beyond the symbol pin at print size, typically 8–14 pt, before a bend, junction or hollow port. Keep the label clear of the port ring.

- Start by aligning ports. Prefer a straight run. For a branch, slide its junction along the parent net so a single elbow meets the destination orthogonally. Move the label before the wire. Use extra bends only to clear a real obstacle. In the OTA example the X tap feeds the second-stage gate through precisely one elbow.
- Draw a thick uninterrupted VDD bar extending about 5 pt past both outer taps. Center its label above. No dangling center stub. A single supply terminal uses a short thick horizontal cap with the lead arriving from below. Separate a common supply from an ordinary signal bus.
- Terminate external signals at hollow circles or keyed ports. Fill true internal junctions. Leave crossing conductors straight, without dots, gaps or bridges. Avoid four-way ambiguity with offset tees. Keep at least ~2 pt visible ink clearance, preferably 3–5 pt, from unrelated lines.
- Use one closed outline for a block. Keep headers inside or fully clear of borders. Dashed inset keys explain one repeated primitive. Offset stacked panels only for mutually exclusive states of one block, with phase and selected source both visible. Keep physically distinct branches explicit.
- Use mirrored geometry for differential branches when it reduces crossings. Reflect geometry and re-evaluate pin orientation, sign and arrow direction. Never mirror glyphs. Place shared bias names on short aligned leads rather than long feedback-looking wires.
- In a constrained brief keep the causal path, new topology and the decisive comparison. A long article may add the phase equivalent, small-signal derivation, control detail and sensitivity plots. A reduced figure still needs its terminals, controlling phases, relevant loads, polarity and readable labels.

## Transfer a visual method to another circuit

Use the measurements below with the [annotation and device recipes](annotations.md). The source figure numbers refer to the hybrid converter article above. Vector values are measured at the printed page. Raster colors and widths are sampled estimates. No source images are needed to build these examples.

| Reference | Design observation | Independent application |
|---|---|---|
| Figs. 2–5 | Phase panels use conductors near 0.82 pt and device strokes near 1.47 pt. Orange, red and blue separate paths. The circuit remains recognizable across state changes. | `interlock` fixes the anchors and matches each conduction state to one command interval. `mdac` follows charge through switching states. |
| Figs. 6–9 | Finer repeated circuits use roughly 0.69 and 1.25 pt strokes. The same coordinates expose the terms that cancel. Green identifies a verified cancellation. | `chopper` tracks two polarities and the zero-offset crossing. Use the time average when durations differ. |
| Fig. 10 | At about 244 pt placed width for a 2032 px raster, a 9 px frame is about 1.08 pt. Markers are about 3 pt wide. | `design_map` cuts three curves through a common model and solves the current constraint. |
| Figs. 11–15 | Pair labeled physical quantities and local implementation views. Keep total power tied to a specified load. | `losses` uses a shared logarithmic axis and a horizontal loss comparison. `amplifier` expands a common-mode controller next to its sensed nodes. |
| Fig. 16 | Structure strokes near 1.01 pt. Blue marks a capacitance and red identifies a physical path. | `section` maps a light-sensitive junction to the two terminals, capacitance and polarity of its readout. |
| Fig. 17 | Use calibrated exterior dimensions and show a local implementation at a legible scale. | `matching` pairs an explicitly illustrative floorplan with two candidate placements. Actual die or board images require source assets. |
| Figs. 18–20 | Stacked channels share horizontal coordinates. Lightweight grid, direct readouts, boxed event and a separate time scale for the zoom. | `scope` uses an analytical oscillator. The sampled background #F7FCF6 and four sampled trace hues are isolated in the scope palette. Do not imitate instrument branding. |
| Figs. 21–23 | Light-to-dark violet surfaces, white sample centers and a quantitative color bar. Estimated wire mesh 0.35 pt and sample diameter 2.9 pt. | `design_map` uses the nine sampled tones in `settling_surface`. The companion plot gives values obscured by the projection. |
| Fig. 24 | Keep module colors stable and tie each share to its denominator. | `budget` compares active area and power for five SAR blocks with absolute values and directly labeled percentages. |

A design reference can inform typographic rhythm, signal priority, density and marker geometry. Decide panel order from the new circuit's cause and effect. Never transport another paper's wiring, numbers, logos or unique artwork into a new example.
