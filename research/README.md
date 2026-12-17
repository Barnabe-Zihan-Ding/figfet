# From a transistor netlist to an IC paper figure

[Study protocol](protocol.md) · [Numerical checks](circuits/README.md) · [Original vs refreshed](adaptation/README.md) · [Planning check](planning.md) · [Reader study design](adaptation/readers.md)

## Start with a circuit

[![19-transistor differential track-and-hold with two transmission gates and a shared bias](figures/sha.png)](figures/sha.pdf)

[Source netlist](circuits/sha.cir) · [Native slide](figures/sha.pptx) · [Vector proof](figures/sha.pdf) · [Regulator example](figures/ldo.pdf) · [Editable regulator](figures/ldo.pptx)

The track-and-hold uses complementary switches, two unity buffers and a common bias. Each switch symbol represents two MOS devices. Trace the output feedback to the input of each buffer. The wire map preserves the two gate signals and every boundary terminal. This example tests readable omission without losing electrical relationships.

## Change one condition

[![Simulated gain and phase at 2 pF and 8 pF](figures/load.png)](figures/load.pdf)

[14-MOS folded-cascode OTA](transfer/README.md) · [Native slide](figures/load.pptx) · [Vector proof](figures/load.pdf)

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
