# From a transistor netlist to an IC paper figure

[Study protocol](protocol.md) · [Numerical checks](circuits/README.md) · [Original vs refreshed](adaptation/README.md) · [Planning check](planning.md) · [Reader study design](adaptation/readers.md)

## Trace a two-phase converter

[![Two synchronous bridges, local DCR feedback and a shared compensation network](figures/current_mode.png)](figures/current_mode.pdf)

[Grouped PowerPoint](figures/current_mode.pptx) · [Vector PDF](figures/current_mode.pdf) · [Implementation](../skills/figfet/scripts/current_mode.py)

Each phase clock sets a latch and restarts its slope ramp. The high-side driver draws its floating supply from the bootstrap capacitor. The nonoverlap logic keeps both gate commands from being high together. Each inductor feeds the common output through its winding resistance.

Follow a blue path back from the sense amplifier. With negligible amplifier input current and $R_S C_S = L/r_L$, the filter voltage tracks the winding resistance drop $r_L i_L$. When the amplified signal plus the ramp exceeds the control voltage, the comparator resets that phase's latch. A rise in output voltage lowers the common command through the transconductance amplifier. The short pulses and ripple sketches show relative timing in this illustrative design. The gate drivers include level shifting.

Run `python skills/figfet/scripts/current_mode.py build/buck --render` to regenerate the 177.8 mm implementation. The OTA and sampling simulations below are independent examples.

## Start with a circuit

[![19-transistor differential track-and-hold with two transmission gates and a shared bias](figures/sha_circuit.png)](figures/sha_circuit.pdf)

[Source netlist](circuits/sha.cir) · [Native slide](figures/sha_circuit.pptx) · [Vector proof](figures/sha_circuit.pdf) · [Regulator example](figures/ldo.pdf) · [Editable regulator](figures/ldo.pptx)

The track-and-hold uses complementary switches, two unity buffers and a common bias. Each switch symbol represents two MOS devices. Trace the output feedback to the input of each buffer. The wire map preserves the two gate signals and every boundary terminal. This example tests readable omission without losing electrical relationships.

### Trace acquisition and hold error

[![Three time-domain views of the differential output](figures/sha_results.png)](figures/sha_results.pdf)

[Editable plots](figures/sha_results.pptx) · [Vector PDF](figures/sha_results.pdf) · [Figure generator](sha_plate.py) · [Optional review sheet](figures/sha_plate.pdf)

The default build writes two separate figures. Select `--only circuit` or `--only results` for one output, or `--only plate` for the combined review sheet.

The 3 pF load case uses the same netlist as the schematic above. All plotted voltages are differential. The first step starts at 20 ns. The output reaches the ±1 mV band at 80 ns and remains there through the end of the evaluation window at 395 ns. The 60.0 ns label measures that interval from the input step to entry into the band. The switch starts to open at 400 ns. At 450 ns the output is 1.257 mV above its 0.3 V target.

## Change one condition

[![Simulated gain and phase at 2 pF and 8 pF](figures/load.png)](figures/load.pdf)

[14-MOS OTA, output model and load sweep](transfer/README.md#build-the-paper-figure) · [Native slide](figures/load.pptx) · [Vector proof](figures/load.pdf)

A fourfold increase in load reduces the unity frequency from 19.22 to 4.835 MHz. The points mark the same transfer on both panels. These are open-loop transfer phases. The stimulus does not establish a feedback loop for a phase-margin measurement.

## Test a plausible error

[![The same gain hides a reversed differential input. Phase exposes the sign error.](figures/polarity.png)](figures/polarity.pdf)

[Native slide](figures/polarity.pptx) · [Vector proof](figures/polarity.pdf) · [DC and polarity checks](transfer/report.json)

Swapping the input gates leaves the magnitude curves superimposed. The first phase sample shifts by 180°. The polarity test requires a stated sign and a low-frequency reference. This is an intentional diagnostic edit.

## Replay

Use a fresh build directory with ngspice, Python, LibreOffice and Poppler installed. Run from the repository root. All simulation runners use the specified original examples. The structural importer does not execute SPICE directives.

```sh
S=skills/figfet/scripts
python research/circuits/run.py build/data
python research/evaluate.py build/data build/trials --render
python research/circuits/validate.py > build/convergence.csv
python research/transfer/replay.py build/folded
python research/transfer/showcase.py build/ota-plate --records build/folded --sweep --render
python research/sha_plate.py build/data build/sha-plate --render
python "$S/netlist.py" research/circuits/sha.cir build/sha.json --draw build/sha.pptx
python "$S/netlist.py" research/circuits/sha.cir build/check.json --verify build/sha.pptx
python "$S/publish.py" build/data/sha_2.json build/settling --width double --render
python "$S/publish.py" research/transfer/nominal.json build/load --compare research/transfer/loaded.json --factor load_f --keys "2 pF" "8 pF" --width transactions --render
```

## What was observed

- **Measurements.** [24 condition records](trials.csv) from six development topologies passed 120 numerical checks against solver-side reference processing. The [convergence table](circuits/convergence.csv) reports the effect of a finer time or frequency grid. The extra folded-cascode OTA is reported separately.
- **Fault injection.** For each of the 24 cyclic pairs a second condition was changed in the metadata. A check of the intended factor alone accepted all 24. Checking all declared conditions accepted none. Reading with the hash omitted accepted all 24 deliberately mismatched sources. With the expected SHA-256 present, all 24 were rejected. These are deterministic controls for known faults, not error-rate estimates on user files.
- **Topology.** Four source decks were drawn and checked. Each also underwent 64 permutations of device declarations. See the [terminal and routing tests](../tests/test_netlist.py). Parameter edits that do not move a wire need a separate source check.
- **Limits.** The models are illustrative Level 1 devices and all data are simulated. There are no silicon measurements, extracted parasitics or human scores. The same four operating points per design are correlated. The [one planning task](planning.md) did not distinguish the four treatments. No ranking of other drawing systems is inferred.

## Revision test

Run `python research/revisions.py build/data build/trials build/revisions` after the replay above. The [paired observations](revisions.csv) cover 24 cyclic updates across six circuit families. For each update a script moved the first abscissa title by 6 pt at print size. Freshness required matching every native mark except the movable abscissa labels to a clean destination plot. We separately measured the displacement. All three arms use the same source records.

| Action | New record visible | Intended move retained | Both |
|---|---:|---:|---:|
| Keep the edited slide | 0/24 | 24/24 | 0/24 |
| Rebuild from new data | 24/24 | 0/24 | 0/24 |
| Refresh with edit transfer | 24/24 | 24/24 | 24/24 |

In 24 separate trials the script overwrote a numerical label. Each conflicted and no merged file was issued. An initial evaluation used the wrong editing scale for the four single-column oscillator cases. Correcting the evaluator to read placement width changed the measured displacement from 12 to 6 pt. The drawings did not change. These repeated scripted interventions exercise one operation, not 24 independent usability ratings. A [separate check](../tests/test_circuit_review.py) changes a load value that is absent from the visible circuit labels.

[Revision guide](../skills/figfet/references/revisions.md) · [Reader study materials](adaptation/readers.md) · [What remains untested](protocol.md#future-external-evaluation)

## Check a frequency window against a closed form

```sh
python research/jitter.py build/jitter --width double --render
```

The [oscillator check](jitter.py) generates a synthetic 1 kHz to 100 MHz SSB sweep and integrates only 100 kHz to 10 MHz. It compares RMS time jitter and the variance shares below and above 1 MHz against independent integrals of the model. The script then reads back the native PowerPoint and checks the source, caption and metric file. This numerical example is separate from the transistor-level trials. See the [measurement guide](../skills/figfet/references/measurements.md#which-offset-range-contributes-the-most-random-jitter) for the JSON fields.
