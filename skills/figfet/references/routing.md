# Place devices, draw wires and check an edited slide

## Start from a circuit

Transcribe terminal order, body connections, shared nodes, input signs, load and operating state independently. Use the netlist or source schematic. Keep the same names in the drawing and the pin map. A visual reference supplies styling only. Do not invent a terminal or a waveform to complete a symmetric composition.

1. Align matched devices on a common axis and reserve clear space for their labels. Leave the PMOS source triangle, complementary control and gate wire visible. Keep external gate leads straight for at least 6 pt. Extend each thick supply rail beyond both outer stems.
2. Try a straight wire, then either one-bend path. Pass **other** nets and device rectangles to the router. At a necessary no-dot crossover, reserve the two tracks deliberately and keep both segments continuous. A crossing must never acquire a bend, dot or endpoint by accident. Include real junctions in the independent map.
3. Use candidate label centers in reading order. If none fits, widen the corridor. Never cover a wire with a white label. Keep the final output and its corresponding input sign unambiguous.

Run this geometry sketch with the skill's `scripts` on the Python path. All values are print points. `place_pair` returns centers and checks both footprints. `route_path` returns a polyline and minimizes bends before distance on the available orthogonal tracks. The device endpoint is outside the supplied obstacle. `occupied` and `wires` take pairs of endpoints, one pair per segment.

```python
from routing import place_pair, route_path, mirror_path, place_label

centers = place_pair(126, 90, [84, 96], size=(36, 26), bounds=(10, 10, 242, 140))
left = route_path((14, 90), (69, 90), boxes=[(32, 78, 48, 98)],
                  clearance=4, bounds=(8, 60, 110, 120))
right = mirror_path(left, 126)
label = place_label((18, 9), [(40, 102), (40, 113)],
                    wires=list(zip(left, left[1:])), bounds=(8, 60, 110, 120))
```

For an asymmetric obstacle on the opposite branch, reroute that branch or move both devices. A mirrored polyline alone does not check clearance. Use `via` sparingly to reserve a shared track or fix the final gate approach. Bound dense searches to the local circuit. If a search fails, recompose the area. Only the supplied obstacles and candidates participate. No general schematic recognition is implied.

## Reopen the actual PPTX

```sh
S=skills/figfet/scripts
python "$S/studio.py" build --only mixer
python "$S/verify_drawing.py" build/mixer.pptx --example mixer
python "$S/render.py" --check --proof-px 880 build/mixer.pptx
python "$S/print_audit.py" build/mixer.pptx --width-mm 177.8 --pdf build/mixer.pdf --strict
```

Stock references are regenerated in a separate temporary directory. Supported full slides are `pair`, `sampler`, `ota`, `comparator`, `amplifier`, `ldo_nodes` with default options, `mixer`, `bandgap` and `shifter`. For a custom drawing keep the approved native master separate.

```sh
python "$S/verify_drawing.py" revision.pptx --approved master.pptx --spec master.json
```

- Use a `Conductors` group of native `Conductor` lines and solid `Junction` dots. Name each MOS group by instance and use `fet`. Keep unrelated marks outside the layer. Legacy examples also use `Wire` and `Supply rail`. Follow [the pin map format](templates.md#scope-of-checks). An optional positive integer `scale` specifies grid units per print point. A `mirrors` entry such as `["M1.G","M2.G",126]` checks reflection around a vertical axis in grid units.
- `electrical` reports physical line and dot differences, displaced MOS D/G/S anchors, symmetry violations and the connectivity rebuilt from those objects. Other anchors come from the approved map. A deliberate reroute requires review even if connectivity is preserved. Ground and clock aliases may have separate drawn islands.
- `review` reports label, shape, style, order and group edits against the master by shape ID. Swapping the two StrongARM input labels trips this check even when the wire map has no errors. Office applications can rewrite IDs or styles on save. Inspect these differences with the [proof tools](proofs.md) before approving a new master. Either list causes a nonzero exit. Unsupported group transforms or effects stop the check.
- A clean report shows agreement with that revision within these checks. Validate the original map, source polarity, omitted terminals, model assumptions and operating conditions separately. Keep the trusted master unchanged while reviewing a candidate. For an extracted panel use its own approved map or check the full source before extraction and inspect its exported crop.

## Reproduce the three studies

Rendering reads bundled samples. To recompute them install ngspice and run the following commands in a working directory. The bundled examples were evaluated with ngspice 46. Each command uses a temporary directory and writes its result to standard output. Compare the samples numerically before updating a figure. The `.json` next to an exported PPTX is its **pin map**. Trace files have the suffix `_samples.json` or `.csv`.

```sh
mkdir -p replay
python "$S/sample_mixer.py" > replay/mixer_samples.json
python "$S/sample_bandgap.py" > replay/bandgap.csv
python "$S/sample_shifter.py" > replay/shifter_samples.json
```

| Study | Evidence and reading order |
|---|---|
| [Gilbert mixer](../scripts/mixer.cir) | [UCSB ECE 219, slide 20](https://web.ece.ucsb.edu/yuegroup/Teaching/ECE219Winter2013/Lecture%20slides%20and%20notes/ECE219-Lec8-Mixer.pdf#page=20). Grounded NMOS bodies. Check the steering pairs, then the sign of the differential output. The 100 ns record starts at 100 ns and uses 4000 samples at 25 ps spacing. Exclude the repeated endpoint. Divide each single-sided output peak by the 20 mV differential input peak. The blue time trace is a Fourier component. |
| [Bandgap core](../scripts/bandgap.cir) | [Bandgap operating principle](https://seas.ucla.edu/brweb/papers/Journals/BRSummer16Bandgap.pdf). Increasing current raises the positive input relative to the negative input. The rising PMOS gate voltage reduces current. Compare the ideal analytic terms to a finite-gain DC sweep at 166 temperatures on the nonzero branch. No startup or dynamic stability model. |
| [Level shifter](../scripts/shifter.cir) | [Cross-coupled topology, Fig. 1(a)](https://www.jstage.jst.go.jp/article/elex/advpub/0/advpub_23.20260084/_pdf#page=3). The inverted input drives M5 and the direct input drives M6. Use local 50% levels of 0.45 and 0.90 V. The nine loads cover 5 to 80 fF. Omitted shunt loads at B, X and Y are 6, 8 and 8 fF. Bodies follow their own rails. |

The studies use original, illustrative device parameters and Level 1 MOS models. They illustrate circuit behavior and drawing checks. They do not predict fabricated performance, device voltage tolerance or post-layout results.
