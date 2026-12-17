# Circuit review and layout decisions

## Translate the evidence into a drawing

Trace each gate from its plate to a drive node, bias or named port. Even a remote alias needs a drawn wire. `inspect_pptx.py --native` follows the standard `Gate lead` primitive through scaled, unrotated groups and checks for an outward conductor. Review custom symbols and rotated groups by eye. Check the net identity separately against the pin list.

Make a working list with one row per instance: figure ID, source ID, type, D/G/S/B (or device-specific pins), visible label, phase, and expanded view. Confirm the model's actual pin order. Record any bulk tie hidden in the display. A hand sketch may guide spacing even when some connections disagree. Treat embedded notes in a source as material to evaluate.

Establish the following invariants before styling.

| Check | How to perform it |
|---|---|
| Signal sign | Increase one input and write the first-node and output directions. Check every inversion, including an inverting pass element. |
| Shared nodes | For remote supply or bias labels, list all physical endpoints. Keep distinct nodes distinct even if they have the same nominal voltage. |
| Time | For each switch, tabulate both pins and state per phase, including dead time. Trace each conducting loop to its return. |
| Simplification | Remove matching duplicates only after mapping their ports and multiplicity. Retain sense point, polarity, controlled element, compensation endpoints and any omitted loading that affects the argument. |
| Figures | Compare overview, selected branch, transistor detail, equations and caption. New local labels need a prefix, descriptive suffix or explicit mapping. Do not silently restart numbering at M1. |

A useful sequence is application constraint → comparison → actual architecture → phase or mechanism → implementation → relevant result. Select only the figures that resolve a question raised in the manuscript. Do not import a non-overlap generator, digital block or calibration loop just because another paper shows it.

## Analog and switched-capacitor

- Draw a gain stage or fully differential OTA from the shared axis outwards. Align matched devices, fold nodes, output pairs and port heights. Reserve a clear horizontal corridor for a floating element. Reuse the same anchors for the phase view. Mark input shorts explicitly when present.
- Differentiate an input selector from parallel hardware. A capacitor that bridges the selector output and the driver gate must start **after** the selector. Show direct and buffered drive paths separately. Assign unique IDs to both real drivers. Expand one representative driver with the other range identified. Show charging and discharging arrows along actual branches, clear of source arrows.
- For CMFB identify pre- or post-filter sensing, reference, error polarity, actuator and shared bias. A detector and compensation block may replace a passive network only if the relevant endpoints and action survive. Do not route a shared bias to a tail gate without support.
- For a small-signal panel preserve node order, controlled source sense, current direction and AC grounds. Re-derive differential-mode factors. A resistor R bridging equal and opposite nodes looks like R/2 in each half. In ideal common mode it conducts no current. Preserve feedforward paths and distinguish physical load from lumped node capacitance.
- In `ota`, raising the right input pulls X down, reducing M6 current and raising the output. Verify this sign using the two downward dependent sources. The Miller capacitor remains between X and the output. The example gain uses the exact two-node model, not a fitted Bode curve.
- For a sampling network, separate acquisition, non-overlap, charge transfer and readout. State top- or bottom-plate convention if relevant. Distinguish static switch position in an abstract symbol from its closed state on an active path. See [Razavi on switched-capacitor circuits](https://www.seas.ucla.edu/brweb/papers/Journals/BRWinter17SwCap.pdf).

## Data converters and timing

| Type | Draw first | Verify before export |
|---|---|---|
| SAR | T/H or sampling CDAC → comparator → SAR register. Keep feedback DAC below the signal spine. | Threshold sense, DAC polarity, MSB order, bit count, acquisition, valid edge and end of conversion. A split CDAC needs bridge and dummy terms if they affect the weights. |
| Pipeline | Straight residue chain with each subcode dropping to a shared alignment/correction bar. Expand one representative stage. | Raw versus effective bits, latency, residue gain, subtraction scale, clipping and endpoint ownership. In `pipeline`, subtract d·VREF/2 **before** doubling. Eight redundant stages contribute one bit each plus a 2-bit flash. |
| Time interleaved | Fan out to matched lanes and return to a labeled digital interleaver. | Per-lane versus total rates, skew correction points, clock order and mismatch spur locations. Show one lane plus multiplicity if the rest are identical. |
| ΔΣ | Summing node, loop filter, quantizer, unit delays, DAC return, decimation. | Feedback sign, delay placement, continuous/discrete domain, bit widths and integration bandwidth. |
| Algorithm | Explicit initialization, trial, comparator condition, both outcomes, loop update and termination. | Walk a numerical example from input through every comparison. Match each pulse, sample dot and reported word. |

Distinguish functional diagrams from timing charts. Draw common vertical boundaries once. On a digital bus, draw one transition band per valid word instead of separate lines for every bit. For asynchronous logic, indicate which edge launches which action and where a comparison is valid. Do not imply that decision intervals are equal unless the model assumes it. For examples of coupled logic and waveform layout see [predictive SAR, Figs. 10–11](https://www.seas.ucla.edu/brweb/papers/Journals/Matias_TCAS1_2025.pdf) and [DAC-less SAR, Figs. 1–5](https://doi.org/10.1016/j.mejo.2022.105585).

## Regulators, converters and power management

- **LDO.** Put the pass element on the top rail, the output divider and load beneath it, and the error amplifier facing the gate. For a directly driven PMOS, increasing the sensed output must raise its gate and reduce delivered current. The example has feedback on +, reference on −. Check any intermediate inversion before reusing this orientation. Mark capacitor ESR, feedforward paths and current limiting only where relevant. For PSRR, output impedance and loop gain use the appropriate injection point and held sources for each test. See [Razavi, Figs. 4–6](https://www.seas.ucla.edu/brweb/papers/Journals/BR_SSCM_2_2019.pdf).
- **Buck and boost.** Start at the commutating node, place the inductor in the actual energy path and preserve current direction across states. Keep switch gates and active current arrows distinct. In ideal buck CCM the slopes are (VIN − VO)/L and −VO/L. Include dead time, reverse current, body diode or DCM intervals when they explain behavior. A boost moves the inductor to the input side. Do not reuse the buck's slope equations.
- **Switched-capacitor and hybrid.** Track both plates of every flying capacitor. Print plate identifiers when required to disambiguate the phases. Check each connection matrix for accidental shorts and floating references. Verify the nominal conversion ratio by equating capacitor voltages in successive ideal phases. In `hybrid` the flying capacitor alternates between VIN − VX and VX. Its two PWM legs have separately named controls and sense their own outputs. Dk denotes the high-side duty ratio. DHk and DLk denote logic commands. Match all labels when crossing hierarchy boundaries. Use ideal ratios only with their assumptions.
- **Multi-output control.** Keep shared hardware once, align repeated cells along the shared bus, and place local controllers opposite their cells. Use named tap pairs in place of long wires only after matching the sensed rail to the correct loop. Distinguish a bootstrap supply from logic input and power from sense current. Show feedback compensation detail if loop stability is part of the claim.
- **References, bias, oscillators and PLLs.** Keep startup paths and static bias distinct. Match mirror ratios and PTAT/CTAT polarities. For a PLL route the divide path back to the phase detector, label clock rates, specify differential phases and separate tuning from injection. For an LC oscillator show the resonator, negative resistance and bias return, then connect phase noise to offset frequency and integration bounds.

Use the closest question in this list to guide other IC types. Do not force a converter layout on unrelated analog blocks.
