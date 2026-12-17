# Transfer probe · folded-cascode OTA

This additional topology tests whether a figure can track a changing load and whether a visually plausible gain plot can conceal a wiring error. The [14-MOS netlist](folded.cir) uses an NMOS differential pair, PMOS folding branches, a replica bias stack and a cascoded NMOS current mirror. The test came after the [six development circuits](../circuits/README.md). Keep its results separate. Data and solver checks were created without calling the figure generator. This is one additional engineering case, with no blind human assessment.

## Reproduce the data

From the repository root, run the pinned source in a new directory with Python 3.9+ and ngspice. The [runner](replay.py) uses only the standard library. A second run with ngspice 46 on the original host reproduced all output bytes.

```sh
python research/transfer/replay.py build/transfer
```

The three plotting inputs contain no reference answers. For the first input use [nominal.csv](nominal.csv) and [nominal.json](nominal.json). Repeat with [loaded.csv](loaded.csv) and [loaded.json](loaded.json). Those two use the same source and change only the output capacitance. The third input pairs [reversed.csv](reversed.csv) with [reversed.json](reversed.json) for the polarity control. Each JSON file identifies the bytes of the corresponding CSV, units, column names and conditions. The [solver report](report.json) supplies independent checks after plotting. Keep the freshly generated hashes with each local replay. Floating-point outputs can differ across platforms.

## Build the paper figure

The default build creates three independent figures. The optional `--overview` flag also exports a [review sheet](../figures/folded.pdf) with continuous panel letters.

[![Folded-cascode amplifier, replica bias and output load](../figures/folded_circuit.png)](../figures/folded_circuit.pdf)

[Edit the circuit](../figures/folded_circuit.pptx) · [Vector PDF](../figures/folded_circuit.pdf) · [SPICE netlist](folded.cir)

The orange arrows show conventional branch current directions. The small sinusoids indicate opposite input phases. The drawing uses a reviewed placement map for this netlist, with the voltage sources represented by labeled terminals. The generator reads the native slide back against the terminal assignments from the deck.

<a href="../figures/folded_model.pdf"><img src="../figures/folded_model.png" width="420" alt="Small-signal controlled source in parallel with output resistance and the load"></a>

[Edit the model](../figures/folded_model.pptx) · [Single-column PDF](../figures/folded_model.pdf)

The control voltage is the positive input minus the negative input. The downward source carries $-G_m v_{id}$, so a positive input drives the output up. The estimate assumes that the external load dominates the output capacitance.

[![Simulated gain, phase and load dependence](../figures/folded_results.png)](../figures/folded_results.pdf)

[Edit the plots](../figures/folded_results.pptx) · [Vector PDF](../figures/folded_results.pdf) · [Figure generator](showcase.py) · [17-point sweep](sweep.csv)

In (a) and (b), each marker denotes the unity crossing of the corresponding gain curve. In (c), the circles come from 17 ngspice runs from 1 to 12 pF. The line uses the input transconductance at the DC operating point. Red and blue identify the 2 and 8 pF loads throughout.

Run the first command for the committed CSV files. For a new simulation, run the last two commands instead. These commands use a fresh output directory and leave the reference records intact.

```sh
python research/transfer/showcase.py build/plate --render

python research/transfer/replay.py build/ac
python research/transfer/showcase.py build/plate-new --records build/ac --sweep --render
```

## Load perturbation

Set the supply to 3.3 V at 27 °C. The 1.2 V common-mode inputs carry opposite 0.5 V AC phasors. For the transfer V(out) / [V(inp) − V(inn)] the differential stimulus is therefore 1 V. Export 721 logarithmically spaced points from 1 Hz through 1 GHz. Magnitude is in dB and phase in unwrapped degrees. The first point is at 1 Hz. Do not turn the open-loop gain into a claim about closed-loop phase margin.

| Load | Gain at 1 Hz | Phase at 1 Hz | Unity crossing | First-order estimate |
|---|---:|---:|---:|---:|
| 2 pF | 93.9512 dB | −0.1483° | 19.2163 MHz | 19.4953 MHz |
| 8 pF | 93.9508 dB | −0.5905° | 4.8346 MHz | 4.8738 MHz |

The approximate 3.975-fold reduction follows the output-pole estimate. The first-order model assumes a unity mirror ratio, negligible internal loading and a dominant external capacitance. It uses the input transistor transconductance divided by 2π times the load capacitance. The program allows 10% relative disagreement for this plausibility check. To compare the plotted crossing with the ngspice measurement, use interpolation in dB versus log frequency with a relative tolerance of 2 × 10⁻⁶ for console rounding.

## Independent checks

1. Recompute all 14 MOS channel currents and input transconductance from the DC node voltages using the saturated level 1 square law with body effect and channel-length modulation. Require at least 50 mV each of overdrive and saturation headroom. For the reference run the smallest margin was 120.7 mV. The largest absolute DC node-current residual was 0.336 nA after rounding. Junction leakage and simulator tolerances are outside this simple hand calculation.
2. Use a solver-side measurement to find log frequency at the single downward 0 dB crossing. Require the result to lie between the bracketing frequency samples and check the trend against the independent first-order estimate.
3. Keep the stimulus labels fixed and deliberately swap the gates of M1 and M2 in a temporary copy of the 2 pF deck. In the reversed case, the +0.5 V phasor on inp drives M2 and the −0.5 V phasor on inn drives M1. The configuration records M2 as the positive source gate. The reference remains V(inp) − V(inn). The maximum magnitude change over all frequencies was below 2.1 × 10⁻¹¹ dB. The phase at 1 Hz moved from −0.1483° to +179.8517°. The expected low-frequency polarity check rejected this controlled error even though the magnitude and unity frequency remained essentially unchanged. This is a solver-side diagnostic. A generic gain chart cannot infer the designer's intended polarity by itself.

The circuits and parameters are original educational examples. These are schematic simulations with illustrative models, no proprietary process, no extracted parasitics and no silicon measurements. The additional topology and its two loads do not establish generalization across independent designs.
