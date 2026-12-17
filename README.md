<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/media/figfet-dark.svg">
    <img src="docs/media/figfet.svg" width="248" alt="FigFET">
  </picture>
</p>

<p align="center">
  <strong>An agent skill for analog, mixed-signal and power IC paper figures</strong><br>
  Turn circuits and data into editable PowerPoint figures, vector PDFs and PNG previews.
</p>

<p align="center">
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/actions/workflows/test.yml"><img src="https://github.com/Barnabe-Zihan-Ding/figfet/actions/workflows/test.yml/badge.svg?branch=main" alt="Figure tests"></a>
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest"><img src="https://img.shields.io/github/v/release/Barnabe-Zihan-Ding/figfet?label=release&amp;color=193fe8" alt="Latest release"></a>
  <a href="requirements.txt"><img src="https://img.shields.io/badge/Python-3.9%2B-285a94" alt="Python 3.9+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-167565" alt="MIT"></a>
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> &nbsp;·&nbsp;
  <a href="#install">Install</a> &nbsp;·&nbsp;
  <a href="gallery/IC-Paper-Figures.pdf">27 print proofs</a> &nbsp;·&nbsp;
  <a href="gallery/options/README.md">Layout options</a> &nbsp;·&nbsp;
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest">Downloads</a>
</p>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/workflow.png">
  <img src="docs/media/workflow.gif" width="100%" alt="FigFET routes a design brief to figure selection, device symbols and print style. Native layers form a StrongARM comparator. Wiring and print checks feed revisions back into composition before export.">
</picture>

[Static view](docs/media/workflow.png) · [How the modules work](docs/workflow.md) · [Animation source](tools/demo.py)

## A figure you can take apart

> Draw my StrongARM comparator at two-column width. Keep the transistor IDs. Show how the first discharge becomes a decision, and carry the node colors into the timing diagram.

[![StrongARM schematic and waveforms during reset, discharge and regeneration](examples/comparator.png)](examples/comparator.pdf)

[Edit the PPTX](examples/comparator.pptx) · [Inspect the vector PDF](examples/comparator.pdf) · [Trace the pins](examples/comparator.json) · [Read the generator](skills/ic-paper-figures/scripts/comparator.py)

Follow the blue branch from the input pair to the falling output. The latch and its time traces share the same node names. In PowerPoint you can move a transistor group, edit a subscript or change a waveform without redrawing the rest.

## Install

From a project directory with Node.js and Python 3.9+ available, use the [Skills CLI](https://github.com/vercel-labs/skills) and select your agent.

```sh
npx skills add Barnabe-Zihan-Ding/figfet --skill ic-paper-figures
python -m pip install python-pptx==1.0.2
```

Use the Python environment your agent will run. For PDF and PNG export, install [LibreOffice and Poppler](docs/setup.md#rendering). To install without Node.js, unpack the [standalone skill](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/figfet-skill.zip) into your client's skills directory. [Setup and troubleshooting](docs/setup.md)

Start a new session with your pin list, sketch or data. The skill identifier is `ic-paper-figures`.

> Use $ic-paper-figures to draw the two switching states in this circuit. Align the devices across both panels, mark the paths that carry current and show three layouts at 177.8 mm.

For an open design, compare the alternatives at the same physical width. Reply with a letter to refine only that version. For example, [these three ADC layouts](gallery/options/adc/compare.pdf) use identical samples and give different amounts of space to the spectrum and linearity plots.

## Explore the gallery

Each entry includes an editable slide, vector proof, PNG and source. Examples use original drawings with analytical or synthetic data.

| [Data converters](gallery/converters.md) | [Analog circuits](gallery/analog.md) |
|:---|:---|
| [![Two-phase MDAC](examples/mdac.png)](gallery/converters.md) | [![Folded cascode with common-mode feedback](examples/amplifier.png)](gallery/analog.md) |
| **6 figures** · Comparators, SAR, pipeline, MDAC and sampling errors | **5 figures** · OTAs, compensation, feedback, filtering and chopping |

| [Power management](gallery/power.md) | [Performance and statistics](gallery/results.md) |
|:---|:---|
| [![Hybrid power converter](examples/hybrid.png)](gallery/power.md) | [![Settling surface and bias limits](examples/design_map.png)](gallery/results.md) |
| **5 figures** · Hybrid and buck converters, gate timing and LDOs | **7 figures** · ADC tests, transients, mismatch, sweeps and power |

| [Devices and layout](gallery/physical.md) | [Reusable artwork](gallery/library.md) |
|:---|:---|
| [![Photodiode and readout circuit](examples/section.png)](gallery/physical.md) | [![Reusable device symbols](examples/symbols.png)](gallery/library.md) |
| **2 figures** · Device cross-section, readout and matching | **2 sheets** · 24 symbol cells, signal paths, status marks and timing bands |

## Run without an agent

From the repository root, [set up Python and the renderer](docs/setup.md), then run the following commands. Omit `--render` to build only the editable decks and review sheet.

```sh
python skills/ic-paper-figures/scripts/studio.py --list
python skills/ic-paper-figures/scripts/studio.py build/adc --only performance --variants --render
```

Open `build/adc/compare.pptx`. Each option also has its own clean slide. The CLI includes three-layout presets for ADC performance and LDO node responses. For other figures the agent constructs alternatives with the [drawing primitives and review tool](skills/ic-paper-figures/references/briefs.md#compare-layouts).

## Check a figure before submission

- **Connections.** Inspect the [pin and polarity rules](skills/ic-paper-figures/references/circuits.md). Six examples provide orthogonal wire maps. The checker detects breaks, shorts and missing junctions against declared pins. Verify the source circuit and operating states independently.
- **Print size.** Use the [geometry and color guide](skills/ic-paper-figures/references/style.md) at the actual inclusion width. The default decks use a 2× editing canvas. The [proof book](gallery/IC-Paper-Figures.pdf) places the examples at 177.8 mm.
- **Evidence.** Supply the raw values and test conditions for quantitative plots. The [results guide](skills/ic-paper-figures/references/results.md) distinguishes conceptual waveforms from numerical claims.

[Development and tests](CONTRIBUTING.md) · [Planning evaluation](evals/README.md) · [Citation](CITATION.cff) · [MIT license](LICENSE)
