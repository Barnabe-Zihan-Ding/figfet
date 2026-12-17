# Build, adapt and verify

The installed skill is self-contained apart from the listed dependencies. Run from its directory, or use absolute script paths and a new output directory in the project. Python 3.9+ and `python-pptx==1.0.2` build decks. The two structural checks use only the standard library. `render.py` needs lxml (installed with python-pptx), LibreOffice's `soffice` and Poppler's `pdftocairo` on PATH. Use Arial if available, otherwise inspect the metrics of the substituted font. No font file is supplied.

```sh
python3 scripts/studio.py build --only hybrid
python3 scripts/inspect_pptx.py build/hybrid.pptx --width-mm 177.8 --native --clean
python3 scripts/render.py --check --proof-px 880 build/hybrid.pptx
```

Use `python3 scripts/studio.py --list` for the catalogue. Select a group with `python3 scripts/studio.py build --category results`. The six groups are `converters`, `analog`, `power`, `results`, `physical` and `library`. Omit both selectors to generate all 42 examples. Rebuilding writes files of the same stem. Keep manual revisions in a separate directory. Export only trusted decks. Verify that the PNG and PDF correspond to the current source. For multi-version export, see [Compare layouts](briefs.md#compare-layouts). The default preview is 1600 px wide. The vector PDF uses the 2× working page size. Set explicit inclusion width in LaTeX.

For [standalone panels](panels.md), use `--panel` and `--columns`. The separate panels use a 1:1 page size.

| Key | Where to adapt | What is modeled |
|---|---|---|
| `ns_sar` | `ns_sar.py` | A 5-bit conversion starts at 21.10 LSB with 0.25 LSB of stored residue. The five comparisons give 10101. Subtract the code center of 21.50 LSB to recover the next residue of −0.15 LSB. The red squares and blue circles compare integrated error power with a white-error model. At OSR 16 the difference is 18.92 dB. |
| `vco` | `vco.py` | The selected capacitor bank and tuning voltage set the 4.983 GHz carrier. Follow the red and blue node voltages to the complementary branch currents. The separate phase-noise model integrates from 100 kHz to 10 MHz. |
| `mixer` | `mixer.py` | The 110 MHz differential input and 100 MHz LO produce a 10 MHz component. Its 63.27 mV peak corresponds to 10.00 dB of voltage conversion gain in the illustrative Level 1 model. The blue sinusoid is the first Fourier component of the gray trace. |
| `bandgap` | `bandgap.py` | The 1∶8 emitter-area ratio sets the current through R1. Follow the opposing voltage slopes to the remaining 1.90 mV peak-to-peak variation over −40 to 125 °C. Circles show selected ngspice DC points on the unloaded conducting branch. Startup and loop dynamics are outside this model. |
| `shifter` | `shifter.py` | Follow the 0.9 V input through the cross-coupled PMOS pair to the 1.8 V output. At 20 fF the simulated rising and falling delays are 62.9 ps and 196.5 ps, measured at half of each local supply. The node sketches use the same rising-edge samples as the full traces. |
| `class_ab` | `class_ab.py` | At 4 ns the sourcing and sinking devices each conduct 120 µA, four times the 30 µA idle current. The output-cell model uses prescribed complementary gate voltages. The common-mode sensing path is shown separately from the differential load response. |
| `multiphase` | `multiphase.py` | An ideal 2:1 stage feeds two buck legs from 4 V. At 2 MHz and 3/8 duty, each 1 µH branch carries 468.75 mA peak-to-peak ripple. A half-period shift reduces the sum to 187.50 mA peak to peak. Both currents feed one output. |
| `sram` | `sram.py` | The largest squares show 354 mV hold and 178 mV read margins for a matched square-law cell. For the DC read test both lines stay high. In the timing panel they float after precharge, develop a differential signal and then receive the write data. |
| `imager` | `imager.py` | Stacked sensor, 4T pixel, electron transfer, column follower and reset and signal samples. SEL stays high. Assume complete transfer and negligible sampling kickback. |
| `adc_system` | `adc_system.py` | Differential arrays, midrail initialization, bit sequence and a zoom of the final comparisons. Each side totals 32C including its dummy. Illustrative settling between exact levels. |
| `pll` | `pll.py` | Integer-N charge-pump PLL. Match UP and DN to edge order, reset delay and net charge. Equal currents cancel during overlap. The passive loop filter has two capacitor branches. |
| `quadrature` | `quadrature.py` | Low-IF I/Q paths, residual vector, signed complex spectrum and image rejection map. Distinguish ideal rejection from an estimate in a finite noisy record. |
| `interleaved` | `interleaved.py` | Two buck states with aligned switch nodes and inductor currents. Exact cancellation assumes equal uncoupled inductors, 50% duty, half-cycle interleaving and continuous conduction without dead time. |
| `link` | `link.py` | Gray-coded PAM4, eye overlays, level distributions, bathtub curves and shared slicer offset. Use model integrals for rare events. Record symbol rate, jitter, voltage noise and the target BER. |
| `register` | `register.py` | Transmission gate with both polarities, complementary clocks, two feedback paths, captured data and clock-to-Q delay. Ideal clock complements and illustrative delays. |
| `hybrid` | `power.py` | Each buck leg regulates a separate output from a shared 2.4 V rail. The ideal duties of 0.75 and 0.50 give 1.8 and 1.2 V. Trace each feedback wire to its own driver and check that the two load powers add to 960 mW. |
| `buck` | `power.py` | Two ideal CCM states, D = 3/8, shared time base. No dead time or parasitics. |
| `ldo_nodes` | `ldo_nodes.py` | Direct-drive PMOS or NMOS with local voltage and current traces. Choose a pulse, load increase or release and one or two columns. See [the brief guide](briefs.md). |
| `charge` | `charge.py` | NMOS turn-off, signal-source charge partition and overlap feedthrough. Show the same voltage scale for the total step and its two components. |
| `ldo` | `power.py` | Direct PMOS feedback plus an illustrative normalized response −x exp(−x), x = t/τ. This critically damped example is independent of any particular transistor model. |
| `ota` | `analog.py` | The first-stage node drives M6 and one plate of the Miller capacitor. Moving from 0 to 2 pF shifts the lower pole from 636.6 to 15.1 kHz and the upper pole from 7.96 to 29.50 MHz in the two-node model. |
| `sar` | `converters.py` | Six ideal synchronous trials. A held input of 0.7125 VREF gives 101101. Change the fraction, then check label placement and both axes. |
| `pipeline` | `converters.py` | Follow the same sample across eight 1.5-bit stages. At an input of +0.41 the first residue is −0.18. Align each subcode with the 2-bit flash result before combining them into the 10-bit output 721. |
| `pair` | `draw_examples.py` | Matched weak-inversion pair with ideal tail, normalized logistic branch currents. |
| `sampler` | `draw_examples.py` | Ideal single-pole acquisition, 90% at ln(10) time constants. |
| `losses` | `results.py` | Synthetic loss components and efficiency. Replace the generated CSV with matched data. |
| `symbols` | `symbols.py` | Twenty-four grouped cells including MOS, BJT, sources, passive devices, switches and wiring conventions. |
| `comparator` | `comparator.py` | Eleven-device StrongARM comparator. Shared CLK aliases, two matched precharge pairs and cross-coupled outputs. The envelopes illustrate decision order only. |
| `amplifier` | `amplifier.py` | Sixteen devices in a folded cascode and CMFB. Equal sensor impedances and negligible amplifier input current give the output average. |
| `filter` | `filter_response.py` | Ideal differential gain RF/RIN with a feedback pole at 1/(2π RF CF). Two independent signal overlays. |
| `chopper` | `chopper.py` | Two commutators and constant input-referred offset. The residual output term is (2D − 1) A VOS with ideal phase averaging. |
| `mdac` | `mdac.py` | Single-ended equivalent relative to common mode. Equal capacitors, ideal gain and no parasitics. Decisions at ±VREF/4 set a signed reference. |
| `interlock` | `interlock.py` | Active-high commands, ideal instantaneous switches and positive load current. Compare 4 ns of overlap with a 4 ns dead interval. |
| `performance` | `performance.py` | Synthetic 10-bit converter. Static transfer and dynamic tests use one nonideal threshold table. 32 MS/s, one coherent 2048-point record per tone, −1 dBFS and 0.18 LSB rms additive noise. |
| `scope` | `scope_view.py` | Ideal Schmitt oscillator. 100 kΩ, 5 pF and supply thirds give first high time RC ln 3 and period 2RC ln 2. The inset retains the original time coordinates. |
| `settling` | `settling.py` | LDO finite-ramp response. Second-order impedance, 0.33 µF, 40 mΩ, 5 and 105 mA. Time from the end of the ramp until last entry into ±2 mV about the new DC level. |
| `variation` | `variation.py` | Reference voltage drift over −40 to 125 °C and a separate seeded TT offset distribution at 25 °C. Box TC uses V(25 °C) in the denominator. Keep both tails. |
| `design_map` | `design_map.py` | Slew-limited single-pole OTA. An editable 3D surface and three slices solve the same model for the 0.1% error crossing. |
| `budget` | `budget.py` | Both rings follow the same block order. Compare the filled power marker with the hollow area marker on each row. Their horizontal separation measures the difference in percentage points. Total active power is 820 µW and area is 0.084 mm². |
| `section` | `section_view.py` | N-well photodiode and ideal transimpedance stage. Positive cathode bias, monochromatic light and negligible dark current. |
| `matching` | `matching.py` | Illustrative 1.20 × 0.96 mm floorplan. Identical eight-unit arrays at 10 µm pitch. The matched centroids cancel a common linear spatial gradient in this model. |
| `notation` | `notation.py` | Copyable annotation specimens and a final-size line-weight key. See [annotation recipes](annotations.md). |

### Reuse the primitives

Copy the scripts directory into a scratch project to modify the examples. Coordinates are print points, with y increasing downward. A symmetric branch changes `side` without reflecting text. The MOS helper returns a pin dictionary suitable for the wiring map.

```python
from symbols import canvas, group, fet, label, line, sub, ground
prs, shapes = canvas(height=72, width=90)
g = group(shapes, "NMOS")
pins = fet(g, 50, 36, pmos=False, side=-1)
line(g, pins["G"], (15, 36))
line(g, pins["D"], (50, 12))
line(g, pins["S"], (50, 58))
ground(g, 50, 58)
label(g, 64, 36, sub("M", "1"))
from symbols import finish_deck
finish_deck(prs).save("device.pptx")
```

Use `horizontal=True` to map an upper terminal to the left. Use `bulk=True` only when connecting the fourth pin. A horizontal PMOS with gate below uses `side=1`. `amp` takes the input edge and center ordinate, plus input side and polarity. Its inputs are ±9 pt vertically, its output is 34 pt forward. `cap` is anchored at its center, contacts ±2.6 pt. `switch` uses ±8 pt, `resistor` ±13 pt and `coil` ±16 pt. Ports sit on wire ends. Name groups by function and subgroups by instance. Whole curves are freeforms. Use a native chart with workbook if the user needs data-cell editing.

For the CSV workflow run `python3 scripts/results.py build/losses.csv build/custom.pptx --at 100`. Input columns in this order:

```csv
mode,load_mA,output_V,conduction_mW,inductor_mW,control_mW,gate_mW,switching_mW
```

Use three mode names (up to ten characters), identical positive current and voltage grids, five nonnegative loss terms and one row per operating point. The selected current must be present for each mode. Pout in mW equals load_mA × output_V. Re-evaluate scale, labels and rounding for real data.

### Star transmission gate

Wire to the returned pin coordinates. `controls=False` hides only the default clock names. All four leads and the inversion bubble remain. Connect `EN` and `EN_BAR` to complementary phases. For a transparent-low latch, drive the plain pin with the inverted clock and the bubble with the true clock. Swap the two clocks on the feedback gate.

```python
from symbols import canvas, group, tg, line, circle, label, finish_deck

deck, root = canvas(90, 132)
cell = group(root, "CMOS sampling gate")
pins = tg(cell, 66, 45)
for name, x in [("A", 25), ("B", 107)]:
    line(cell, pins[name], (x, 45))
    circle(cell, x, 45)
    label(cell, x, 35, name)
finish_deck(deck).save("sampling_gate.pptx")
```

### Scope of checks

`check_wiring.py` reads the generated JSON for `comparator`, `amplifier`, `ldo_nodes`, `ota`, `pair`, `sampler`, `mixer`, `bandgap` and `shifter`. For a new design declare `expected` independently from an authoritative pin list. Use `pins` for exact integer coordinates, `wires` for orthogonal polylines, `dots` for physical junctions and optional `rails` for supply styling. Distinct terminals of a component remain separate. Specify one connected drawn island per expected name. Use separate island keys for remote equal labels or separate grounds and verify their logical equivalence manually.

```json
{"expected":{"A":"net","B":"net","C":"net"},
 "pins":{"A":[0,5],"B":[8,5],"C":[4,0]},
 "wires":[[[0,5],[8,5]],[[4,0],[4,5]]],"dots":[[4,5]]}
```

A bare interior X does not join. Endpoints touching another line, explicit dots and pins do join. A missing dot on a tee, overlap, dangling end, mixed-net island or open net fails. Do not split a crossing wire at an unconnected crossing. Decorative paths must stay outside this map. It is a check of the supplied geometry and pin list, not a SPICE parser, image recognizer, switch simulator or electrical sign-off.

`inspect_pptx.py` inventories slide objects and direct-format font sizes. `--native` requires groups, native shapes and text, and rejects picture objects. Omit it for mixed photos. `--clean` rejects speaker text. This does not audit all hidden metadata, picture fills, inherited styles, group transforms, or visual overlap. Use the rendered PDF to verify typography. The editable PPTX uses native subscript runs. The renderer uses a temporary deck to compensate for Impress shrinking subscripts to about 58%. `--sub-scale 1` disables that adjustment. Check output on the destination machine.

`--width-px 1600 --proof-px 880` exports the full PNG and an additional `.proof.png` directly from the vector PDF. `--check` also requires pdftotext, pdffonts and pdfimages. It verifies one page with selectable text, embedded fonts, text bounds, absence of images and nonempty opaque PNGs with white edges. The renderer also rejects Chinese and other unsupported scripts in slide text and extracted PDF words. Review the wording and any outlined or raster lettering by eye. It cannot establish whether the intended font was substituted or detect every internal collision. Omit `--check` for figures with photographs or raster maps. Recheck font names, a dense label, a thin dashed guide and a filled junction before delivery.

Rerender after every change affecting layout. Inspect the exported proof, not just its object list. If the destination is a manuscript, also check the placed figure, the caption and neighboring page at the actual inclusion width.
