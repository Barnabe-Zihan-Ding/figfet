# From a description to a drawing

The agent reads the request in context. Use this guide when the author describes a phenomenon, asks for the main figure or wants advice on which figure would help. They need not know the name of any example. The Python scripts implement editable geometry and analytical examples. They do not parse prose.

## Decide what the reader should see

Identify the **subject**, the **event or comparison**, and **what must be visible**. Read exclusions and corrections before picking a layout. “Show only the step up in load” specifies which edge to draw. “Add small waveforms only at the output and the gate” limits the annotations. Keep the rest of the circuit electrically intact. An author who says “Skip the full curve” may still want a local sketch. Retain the last agreed constraints unless superseded.

- **Where is the contribution?** One overview or a transistor implementation. Preserve the full causal path through the new part. Use a local inset for a duplicated internal cell. Prefer separate views if the authors are comparing two implementations.
- **What happens when …?** Put the stimulus and response at the affected nodes of one circuit. Show a short path and local traces. Use matched circuit snapshots if the switch connectivity changes. Use stacked timing if the order of events is itself the claim.
- **How much, how fast, under what conditions?** Select a quantitative plot with units, source values and the defining threshold. For an overview plus an accurate number, use the main circuit with a separate aligned plot. A miniature waveform cannot substitute for a calibrated plot.
- **Why is one case better?** Hold unrelated geometry and axes fixed. Highlight only the causal difference. A marked failure needs a defined criterion. Compare the results under matching conditions.
- **What is missing from this paper?** Map each unsupported claim to the least complicated evidence that would resolve it. Skip material already readable in the existing figures. If the user asks only for advice, return the proposed figures and reasons without changing files.

## Draw a complete system

For a two-phase peak-current buck, build the standalone reference with `python "$FIGFET/scripts/current_mode.py" build/buck --render`. The slide and PDF are at final size. Treat it as a routing example and redraw the author's actual control scheme.

1. Follow one complete path from decision to actuator to plant. Repeat that geometry for each physical channel. Use a shared bus for a shared node. Stack outlines only for alternate states of one block.
2. Give the sensing return a clear lane above each bridge. Use a second, uninterrupted route for the common voltage loop. Keep drivers, gate leads, supply references, sensing polarity and real summing nodes explicit. A repeated internal function such as dead-time generation can stay a block with visible ports.
3. Verify the loop in both directions. In the example, a positive current raises the left plate voltage of the sensing capacitor relative to the output. With matched time constants, `R_S C_S = L / r_L`, that voltage tracks the winding resistance drop. The compensated current signal resets its own latch. A higher output lowers the shared peak command. The small pulse and triangular trace show relative timing only.
4. Move linearized equivalents and calibrated results to their own figures. Keep the same node vocabulary across the set. A gallery montage can be split even if its original examples use shared letters.

## Starting points

Use the nearest starting point from the table. Combine or redraw as needed. None of the example diagrams identifies an unspecified user's design. A new charge pump, PLL, bandgap or switched network can use the shared symbols and plot helpers without a dedicated template.

If the author names an individual panel, a set of views or a new column width, follow [standalone panels](panels.md) on the selected revision.

| What the author means | Best starting point | Keep visible |
|---|---|---|
| “Show where the previous conversion error goes and how it changes noise in band.” | `ns_sar` | Match the feedback sign to the residue definition. Show the trial levels, noise transfer and integrated power over the same band. |
| “Show the tuning range, the selected band and the noise at that bias.” | `vco` | Trace the tank and bank code to the selected point. Distinguish offset frequency from carrier frequency and state the jitter integration band. |
| “Which LO pair conducts, and where does the difference tone land?” | `mixer` | The 110 MHz differential input and 100 MHz LO produce a 10 MHz component. Its 63.27 mV peak corresponds to 10.00 dB of voltage conversion gain in the illustrative Level 1 model. The blue sinusoid is the first Fourier component of the gray trace. |
| “Why does the reference bend after first-order compensation?” | `bandgap` | The 1∶8 emitter-area ratio sets the current through R1. Follow the opposing voltage slopes to the remaining 1.90 mV peak-to-peak variation over −40 to 125 °C. Circles show selected ngspice DC points on the unloaded conducting branch. Startup and loop dynamics are outside this model. |
| “Why is one edge slower when crossing voltage domains?” | `shifter` | Follow the 0.9 V input through the cross-coupled PMOS pair to the 1.8 V output. At 20 fF the simulated rising and falling delays are 62.9 ps and 196.5 ps, measured at half of each local supply. The node sketches use the same rising-edge samples as the full traces. |
| “Show why a small bias current can still drive a large load.” | `class_ab` | Mark one instant and draw the active source and sink. Match the current arrows, load polarity and feedback return. |
| “How do the flying capacitor and two buck legs share a load?” | `multiphase` | Show the intermediate rail, shared output, phase offset and sum of the two inductor currents. Use hybrid for independent outputs. |
| “Why is read stability lower than hold stability, and when can we sense the bit?” | `sram` | Link the selected cell and its access devices to mirrored transfer curves, margin squares and precharge, word line, sense and write events. |
| “Show how a selected pixel reaches the two sampling capacitors.” | `imager` | Stacked sensor, 4T pixel, electron transfer, column follower and reset and signal samples |
| “Which capacitor moves after each SAR decision?” | `adc_system` | Differential arrays, midrail initialization, bit sequence and a zoom of the final comparisons |
| “Why are there two short pulses when the PLL is locked?” | `pll` | Integer-N charge-pump PLL |
| “How does quadrature error leave a spur on the other side of zero?” | `quadrature` | Low-IF I/Q paths, residual vector, signed complex spectrum and image rejection map |
| “Why is the output ripple smaller when both phases run?” | `interleaved` | Two buck states with aligned switch nodes and inductor currents |
| “How much timing margin remains at the target BER?” | `link` | Gray-coded PAM4, eye overlays, level distributions, bathtub curves and shared slicer offset |
| “Which latch is holding when the output changes?” | `register` | Transmission gate with both polarities, complementary clocks, two feedback paths, captured data and clock-to-Q delay |
| “When the load increases, how does the LDO gate voltage change to bring the output back?” | `ldo_nodes` | Load event, sensed droop, correct amplifier input, gate action, pass current and recovery |
| “Just show the regulator schematic. Leave out the small waveforms.” | `ldo_nodes --nodes none` | Pass device, sense tap, reference, EA and output. Drop path arrows with `--no-flow` when requested |
| “Explain the equation for the LDO step response.” | `ldo` | Regulator plus normalized response with explicit assumptions |
| “How far does the output swing on loading and unloading? How many microseconds does it take to settle?” | `settling` | Shared axes, old/new levels, edge duration and final entry. Use actual data for device results |
| “Why does the hold voltage jump when the switch opens?” | `charge` | Hold node, injection and coupling terms. For continuous acquisition use `sampler` instead |
| “Which node falls first? How does positive feedback flip the latch?” | `comparator` | Preset state, competing discharge paths, node names and regeneration. A different latch needs different connectivity |
| “Which bit does the binary search try next, and when is the result latched?” | `sar` | Trial, comparison, update, end condition and one consistent sample |
| “How does the residue get to the next stage?” | `pipeline` or `mdac` | Choose architecture for stage alignment, local phase views for reference selection and charge transfer |
| “How do the two drivers share a feedback loop?” | `amplifier` | Actual output sensing, control polarity and actuator. Trace the physical loop before simplifying |
| “How does the compensation capacitor split the two poles?” | `ota` | Match Miller endpoints to the model and compare the correct gain quantity |
| “Where does the offset go when we combine the two phases?” | `chopper` | Both polarities and the duration-weighted residual |
| “Show the direction of signal flow around both feedback loops.” | `filter` | Direction overlays alongside each physical feedback branch |
| “Can both switches conduct during commutation? What carries the current during dead time?” | `interlock` | True conduction interval and device orientation. For two ideal current slopes use `buck` |
| “Zoom in on a few cycles after startup so I can see the period.” | `scope` | Same records, explicit zoom window and channel labels |
| “Show process corners and mismatch separately.” | `variation` | Process, temperature, histogram count, tails and actual units |
| “Which combinations of current and capacitance meet the timing limit?” | `design_map` | Surface and numerical slices with the same model and limit |
| “How does SNDR vary with input frequency?” | `performance` | Only requested spectrum, sweep or static panels. Do not add unrelated panels for symmetry |
| “Which block consumes the most power?” | `budget` | Components at the same operating point. Omit area if absent |
| “Where do the savings come from at light load?” | `losses` | Matched operating points, signed difference and loss contributions |
| “How do the parasitics map to the device cross section?” | `section` | Terminal polarity, material regions and linked equivalent |
| “How should I place these two sets of unit cells?” | `matching` | Unit coordinates, dummies and geometric relation |

## Draw small waveforms that mean something

Use `node_wave.pulse` for the node response the author wants the reader to notice. A local waveform is a path in its own group. It is not a wired branch. Keep a gap from the conductor and use the same label and color as the actual node. Reserve space near the net before routing the rest of the circuit. Avoid decorative axes, duplicate labels or an extra panel unless the time or amplitude scale matters.

1. Distinguish a sustained change of operating point from a finite pulse. The input may step, the output may dip and recover, and a control node may settle at a different voltage. Never stamp identical square pulses onto all three. Anchor all traces to one event. Preserve both samples at an abrupt edge and the actual delay before a response.
2. Follow the loop in the user's topology. With direct PMOS gate drive and a rising load, VOUT and VFB dip, VG falls and IP increases. On release the changes reverse. A directly driven NMOS requires VG to rise to source more current. Check headroom, extra inverters, feedforward or a flipped pass-device orientation before transferring this example. A rising/falling signal-flow arrow in the schematic indicates causality, not voltage polarity.
3. If numbers or real waveforms are requested, locate the source, units and probe names. With no records offer a clearly qualitative sketch or specify the missing columns. Keep unknown values out of the figure. If a baseline topology is unspecified in an illustrative request, choose a conventional example, state it and continue. For an exact redraw, ask only for necessary unresolved inputs.
4. Interpret one-column as a physical constraint. Recompose rather than scale an entire double-column figure. Inspect a small preview and verify that no callout appears electrically connected. If the request names specific nodes, inspect the saved **Trace /** groups and check the rendered output against the requested subset.

### Editable LDO example

```sh
python3 scripts/studio.py build --only ldo_nodes --event apply --device pmos --nodes iload vg vout --single
python3 scripts/check_wiring.py build/ldo_nodes.json
python3 scripts/inspect_pptx.py build/ldo_nodes.pptx --native --clean --width-mm 88.9
python3 scripts/render.py --check --proof-px 600 build/ldo_nodes.pptx
```

Use `apply` for a load increase, `release` for a decrease, and `pulse` for both edges. Valid trace names are `iload`, `vout`, `vfb`, `vg` and `ip`. `--device nmos` moves the source to the output and swaps the amplifier inputs. Assume sufficient available gate drive. The model ignores the incremental divider current and uses normalized time, capacitance and transconductance. For a unit load increase and u ≥ 0, ΔVOUT = −u exp(−u), ΔIP = 1 + (u − 1) exp(−u). The derivative of the voltage equals ΔIP − ΔILOAD. Negative steps use reversed signs. These are qualitative small-signal envelopes, not measured performance.

### Reuse at another node

```python
from node_wave import pulse
from symbols import BLUE, canvas, finish_deck, label, sub

prs, g = canvas(48, width=96)
pulse(g, 11, 8, 74, 17, [(0, 1), (2, 1), (2, 0), (6, 0)], BLUE, "reset",
      guides=(2,), baseline=0, window=(0, 6), limits=(0, 1))
label(g, 48, 36, sub("V", "RST"), BLUE)
finish_deck(prs).save("reset.pptx")
```

For a real trace, supply the original time/value pairs. Use the same `window` for timing comparisons and same `limits` for magnitude comparisons. Independent autoscaling suits qualitative direction only. Guides and baselines use the original units. Check for clipped events, top/bottom inversion, missing samples or too many traces competing for one space. Do not relabel normalized examples as the user's data.


## Compare layouts

Use the user's language in the conversation. Translate every in-figure phrase into English, including review headings, insets, legends and footnotes. Use short technical terms such as **Reset**, **Integrate**, **Load increase** and **Load release**. Retain the author's variable, sign, clock and unit conventions. Do not paste the request into the artwork.

When the author asks for “a few layouts to choose from,” keep the content fixed and decide which aspect of the presentation merits comparison. If an inline pulse, exact panel order or other placement is mandatory, preserve it in **all** candidates. Organize the remaining space in different ways. Offer a single version for a direct correction or a selected layout.

```sh
python3 scripts/studio.py build/loop --only ldo_nodes --variants --render
python3 scripts/studio.py build/adc --only performance --variants --render
```

- The LDO preset compares local node traces, a shared time base and a circuit over a signal sequence. Combine it with `--event apply --nodes iload vg vout --single` for a three-trace single-column review. For this preset at least one trace is required.
- The ADC preset shows the same synthetic samples as four balanced panels, a wide spectrum, or two full-width linearity plots. Check the new panel letters before citing a panel in the manuscript.
- For other requests, **compose the alternatives** from a shared circuit or data source. Use `from options import save_options` and `save_options("build/custom", "loop", [("Local detail", a), ("Timing first", b)], proofs=True)` for single-slide Presentation objects. With existing drawings use `python3 scripts/options.py build/custom Local_detail.pptx Timing_first.pptx --render`. Supply short English stems or use the Python API for custom titles. No automatic layout changes are made by the combining tool.
- Use a fresh folder, two to eight shape-only decks from this toolkit at the same width and editing scale, with no notes, links or embedded items. Break unusually tall sets into batches. The output contains individual native drawings, a vertically stacked `compare.pptx` and `options.json`. With rendering enabled, each drawing and the review sheet also has a PDF plus large and small PNGs.
- Inspect **each** candidate, not just the sheet. Verify all text in English, the same mandatory nets and samples across versions, clearance around the new labels and the actual print width. Share the stacked preview, point out the strongest version for this paper's claim and link the individual files. Keep the original A/B/C options available after selection.
