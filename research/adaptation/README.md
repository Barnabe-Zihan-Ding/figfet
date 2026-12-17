# When a circuit changes, does the figure change with it?

This [paired regression](replay.py) exercises the two development examples that motivated parameter refresh. Both use ngspice schematic simulations with illustrative device models. The independent unit here is a design. Two designs and two named edits cannot estimate a general success rate. The [future reader protocol](readers.md) has no participant results.

## Recorded comparison

Both arms received the same original netlists and stored samples. The control was [FigFET v2.2.0](https://github.com/Barnabe-Zihan-Ding/figfet/tree/4f617406be397204c8a48eaedbcf15851bc8d3ed). The second arm used the current study generators. Both produced identical native geometry and labels for each unchanged example.

| Intervention | Frozen generator | Current generator |
|---|---|---|
| Mixer LO changed from 100 to 90 MHz, old samples retained | Returned the unchanged 10 MHz drawing | Blocked with a source mismatch |
| Same mixer after resampling | Failed with `KeyError: 1` | 20 MHz stem and labels at 20, 160, 200 and 380 MHz |
| Reference R2 changed from 53.1 to 51 kΩ, old samples retained | Returned the unchanged 53.1 kΩ drawing | Blocked with a source mismatch |
| Same reference after resampling | Retained 53.1 kΩ and 1.90 mV. All nine updated DC markers fell outside the plotted range | 51 kΩ, analytic variation of 11.05 mV, all nine markers inside the frame |

A deliberate block counts only as detection of stale samples. A fresh build must produce the requested slide. The frozen release provided fixed studies. This comparison measures how they handle changes beyond that original use.

## Reproduce

Start with a trusted full Git checkout that contains the frozen commit. Install the repository requirements and ngspice. Run these commands at the repository root.

```sh
mkdir -p build
python research/adaptation/replay.py > build/adaptation.json
```

Compare the output with [the recorded run](results.json). The JSON includes the source fingerprints, ngspice output hashes, inspected annotations, native mark signatures and exact failure messages. Floating-point bytes may differ by platform. The exit status checks the original geometry, detection of stale samples and successful current regeneration. Use [study refresh](../../skills/figfet/references/adapt.md) to keep an editable copy of each new slide and its raw data.

The script expands the frozen scripts from Git into temporary storage. It first verifies that the unmodified demonstration decks match fixed SHA-256 hashes and that the initial caches are identical. For each version it runs `studio.py` on the original, changes only the specified text in the source, and draws again. Finally it runs that version's sample exporter and repeats the same drawing command. There are no edits to the rendered labels. The native reader and acceptance rules are common to both versions.

## Independent source and output checks

The evaluator invokes ngspice directly on each pinned deck before and after its edit. It does not call either study's metric or plotting functions for reference answers.

- **Mixer.** Use the final 100 ns sampled every 25 ps. Exclude the endpoint to obtain 4,000 samples. Project the raw differential drives onto sine and cosine at 10 MHz intervals through 130 MHz. Verify the strongest output bin between 10 and 50 MHz against the drive difference. With RF fixed at 110 MHz, the new 20 MHz component measures 63.272913 mV peak and 10.003791 dB voltage gain. Require the four product labels, both input frequencies, amplitude and gain at their displayed precision. Infer the blue stem's frequency from the visible x-axis ticks to within 0.001 MHz.
- **Bandgap.** Read all 166 reference voltages over −40 to 125 °C. Simulated peak-to-peak variation increases from 1.904006 to 11.046400 mV. Evaluate the analytical infinite-gain approximation separately with the specified resistor and the logarithmic PNP saturation-current model. Its new 11.045254 mV excursion supplies the rounded figure annotation. Require the resistor and analytical labels. Map the nine native marker centers through the plotted temperature and voltage ticks. Require errors below 0.001 °C and 0.001 mV and no out-of-range voltages.

These checks cover selected values, positions and native signatures. Electrical review, print rendering and reader performance are separate parts of the [study protocol](../protocol.md).
