<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/media/figfet-dark.svg">
    <img src="docs/media/figfet.svg" width="248" alt="FigFET">
  </picture>
</p>

<p align="center">
  <strong>An agent skill for IEEE-style IC paper figures</strong><br>
  Turn schematics, timing and data into editable PowerPoint figures, vector PDFs and PNG previews.
</p>

<p align="center">
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/actions/workflows/test.yml"><img src="https://github.com/Barnabe-Zihan-Ding/figfet/actions/workflows/test.yml/badge.svg?branch=main" alt="Figure tests"></a>
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest"><img src="docs/media/release.svg" alt="Latest release"></a>
  <a href="requirements.txt"><img src="https://img.shields.io/badge/Python-3.9%2B-285a94" alt="Python 3.9+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-167565" alt="MIT"></a>
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> &nbsp;·&nbsp;
  <a href="#install">Install</a> &nbsp;·&nbsp;
  <a href="gallery/README.md">Gallery</a> &nbsp;·&nbsp;
  <a href="gallery/FigFET-gallery.pdf">42 proofs</a> &nbsp;·&nbsp;
  <a href="gallery/options/README.md">Layouts</a> &nbsp;·&nbsp;
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest">Downloads</a>
</p>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/workflow.png">
  <img src="docs/media/workflow.gif" width="100%" alt="A design brief feeds figure selection, symbols and print style. Place devices, route nets and label nodes. Check, refine and export in three formats.">
</picture>

[Static view](docs/media/workflow.png) · [How the modules work](docs/workflow.md) · [Animation source](tools/demo.py)

## Selected works

[![Exploded imager stack, low-IF receiver with image spur and a PAM4 eye with timing margin](docs/media/selected.png)](gallery/FigFET-gallery.pdf)

[Stacked sensor](examples/imager.pdf) · [Image rejection](examples/quadrature.pdf) · [PAM4 timing](examples/link.pdf) · [Editable originals](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/FigFET-editable-examples.zip)

## Install

From a project directory with Node.js and Python 3.9+ available, use the [Skills CLI](https://github.com/vercel-labs/skills) and select your agent.

```sh
npx skills add Barnabe-Zihan-Ding/figfet --skill figfet
python -m pip install python-pptx==1.0.2
```

Use the Python environment your agent will run. For PDF and PNG export, install [LibreOffice and Poppler](docs/setup.md#rendering). To install without Node.js, unpack the [standalone skill](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/figfet-skill.zip) into your client's skills directory. [Setup and troubleshooting](docs/setup.md)

Start a new session, attach your pin list, sketch or data and invoke `$figfet`. [Upgrading from v1](docs/setup.md#upgrading-from-v1)

## Bring your own circuit or data

### System implementation

> Use $figfet to draw my two-phase buck for a double column. Trace each current-sense path back to its PWM latch and show how the two phases share the voltage loop.

[![Two interleaved synchronous buck phases with bootstrap drivers, inductor DCR sensing in blue and an outer voltage loop](research/figures/current_mode.png)](research/figures/current_mode.pdf)

[Edit the circuit](research/figures/current_mode.pptx) · [Vector PDF](research/figures/current_mode.pdf) · [Follow the loops](research/README.md#trace-a-two-phase-converter) · [Drawing source](skills/figfet/scripts/current_mode.py)

### Simulation results

> My OTA has a different load in each AC run. Plot gain and phase, then check how closely the unity crossings follow the output-pole estimate.

[![Simulated gain, phase and unity frequency of a folded-cascode OTA with a 17-point capacitive load sweep](research/figures/folded_results.png)](research/figures/folded_results.pdf)

[Edit the plots](research/figures/folded_results.pptx) · [OTA schematic](research/figures/folded_circuit.pdf) · [Small-signal model](research/figures/folded_model.pdf) · [SPICE netlist](research/transfer/folded.cir) · [Reproduce all three](research/transfer/README.md#build-the-paper-figure)

The same red and blue markers follow the 2 and 8 pF loads across all three panels. The simulated unity-gain frequency drops from **19.22 to 4.835 MHz**. The circuit, model and plots each have their own editable file.

<details>
<summary><strong>Time-domain example</strong> · Differential track-and-hold, acquisition and hold error</summary>

> Mark the sampling edge, settling to within 1 mV and the error after the switch opens.

[![Input, held and buffered voltages with a settling interval and the differential hold error](research/figures/sha_results.png)](research/figures/sha_results.pdf)

[Edit the plots](research/figures/sha_results.pptx) · [Edit the circuit](research/figures/sha_circuit.pptx) · [SPICE netlist](research/circuits/sha.cir) · [Replay the transient](research/README.md#replay)

</details>

[Download the six paper figures](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/FigFET-Paper-Examples.zip) · [Supported netlists](skills/figfet/references/netlist.md) · [36 figure questions](skills/figfet/references/questions.md) · [Plot from CSV](skills/figfet/references/measurements.md) · [Check input polarity](research/README.md#test-a-plausible-error)

## Redraw an existing schematic

> Use $figfet to redraw this circuit for two columns. Preserve the device IDs, show the two opposing paths and keep the caption separate.

[Follow the redraw workflow](skills/figfet/references/redraw.md) to transcribe visible pins and plan a fresh layout. The circuit export checks path and label colors, typography, likely text collisions and unwanted title or footer strips before replacing the proof. Verify ambiguous junctions against the source.

## Revise a figure after a new run

> Keep my label positions, use the new load sweep and update the unity crossing in the table.

[Find controlled comparisons](skills/figfet/references/revisions.md#select-compatible-records) · [Carry a plot edit forward](skills/figfet/references/revisions.md#update-a-plotted-run) · [Check a schematic revision](skills/figfet/references/circuit_review.md) · [Bind a table entry](skills/figfet/references/revisions.md#bind-a-repeated-number-to-its-source)

The [revision experiment](research/README.md#revision-test) compares keeping the previous figure, rebuilding from scratch and transferring local annotation edits. Every new run gets its own folder.

## One prompt, three layouts

> Use $figfet to plot my ADC data across two columns. Make the spur that limits SFDR easy to find. Keep the dynamic performance, DNL and INL. Show three options.

[![The same ADC data in three arrangements, with the spectrum-first option selected](docs/media/layouts.png)](gallery/options/README.md)

All three layouts use the same samples. In B, the spectrum spans the top row and leaves room to mark the third harmonic.

[Edit B](gallery/options/adc/performance_B.pptx) · [Vector PDF](gallery/options/adc/performance_B.pdf) · [Compare ADC and LDO layouts](gallery/options/README.md)

## Export a single panel

> Take panel (a) from the pipeline ADC. Give me single- and double-column versions without the panel letter. Keep the blocks and wires editable.

The wide version runs left to right. The narrow version folds the eight stages into two rows. Select one letter, several or all.

[Panel guide](skills/figfet/references/panels.md) · [Download both widths](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/FigFET-panels.zip)

### Enlarge a device on request

> Make M1 in the mixer 15% larger. Keep the other devices and the three connections unchanged.

FigFET saves a full drawing with the requested change and checks the three lead endpoints. If the symbol cannot fit safely, reflow the branch or extract a [separate editable detail](skills/figfet/references/focus.md). The original stays intact.

## Explore the gallery

[All collections](gallery/README.md) · [Featured RF receiver](examples/quadrature.pdf) · [Choose a figure by topic](skills/figfet/references/briefs.md)

Each drawing includes an editable slide, vector proof, PNG and generator. The examples use analytical models, synthetic data or illustrative ngspice runs.

| [Data converters](gallery/converters.md) | [Analog and RF circuits](gallery/analog.md) |
|:---|:---|
| [![Noise-shaping SAR](docs/media/collections/converters.png)](gallery/converters.md) | [![Cross-coupled LC oscillator](docs/media/collections/analog.png)](gallery/analog.md) |
| **8 figures** · Noise shaping, SAR switching, pipelines and sampling | **11 figures** · Oscillators, mixers, Class-AB drive, references and PLLs |

| [Power management](gallery/power.md) | [Performance and statistics](gallery/results.md) |
|:---|:---|
| [![Interleaved hybrid converter](docs/media/collections/power.png)](gallery/power.md) | [![112 Gb/s PAM4 eye](docs/media/collections/results.png)](gallery/results.md) |
| **7 figures** · Interleaving, hybrid conversion, dead time and LDO response | **8 figures** · PAM4, spectral purity, settling, variation and power budgets |

| [Sensors and layout](gallery/physical.md) | [Digital timing and symbols](gallery/library.md) |
|:---|:---|
| [![4T pixel and column sampling](docs/media/collections/physical.png)](gallery/physical.md) | [![6T SRAM cell and noise margins](docs/media/collections/library.png)](gallery/library.md) |
| **3 figures** · Stacked dies, device cross-sections and capacitor matching | **5 figures** · SRAM, level shifting, registers, symbols and annotations |

## Run without an agent

From the repository root, [set up Python and the renderer](docs/setup.md), then run the following commands. Omit `--render` to build only the editable decks and review sheet.

```sh
python skills/figfet/scripts/studio.py --list
python skills/figfet/scripts/studio.py build/adc --only performance --variants --render
python skills/figfet/scripts/studio.py build/panels --only pipeline --panel a --columns both --render
python skills/figfet/scripts/emphasize_mos.py examples/mixer.pptx build/mixer-emphasis --group M1 --scale 1.15 --render
python skills/figfet/scripts/focus_device.py examples/mixer.pptx build/m1 --group M1 --scale 1.5 --render
```

Open `build/adc/compare.pptx`. Each option also has its own clean slide. The CLI includes three-layout presets for ADC performance and LDO node responses. For other figures the agent constructs alternatives with the [drawing primitives and review tool](skills/figfet/references/briefs.md#compare-layouts).

## From schematic to simulation

[Mixer](examples/mixer.pdf) · [Bandgap reference](examples/bandgap.pdf) · [Level shifter](examples/shifter.pdf)

Trace each result to the [netlist and replay instructions](skills/figfet/references/routing.md). After a PowerPoint edit, read back the wires, junctions and MOS terminals and compare every label with the approved drawing.

## Check a figure before submission

- **Connections.** Inspect the [pin and polarity rules](skills/figfet/references/circuits.md). The inspector checks for a visible wire at each standard MOS gate. Nine examples support [PPTX readback](skills/figfet/references/routing.md) against a reviewed pin map. The checker detects breaks, shorts and missing junctions against declared pins. Verify the source circuit and operating states independently.
- **Changes.** [Check the placed figure and compare two PDFs](skills/figfet/references/proofs.md). The difference image shows moved strokes and recolored paths. A fixed master protects each of the 24 library symbols.
- **Print size.** Use the [geometry and color guide](skills/figfet/references/style.md) at the actual inclusion width. The default decks use a 2× editing canvas. The [proof book](gallery/FigFET-gallery.pdf) places the examples at 177.8 mm.
- **Evidence.** Supply the raw values and test conditions for quantitative plots. The [results guide](skills/figfet/references/results.md) distinguishes conceptual waveforms from numerical claims.

[Development and tests](CONTRIBUTING.md) · [Planning evaluation](evals/README.md) · [Citation](CITATION.cff) · [MIT license](LICENSE)
