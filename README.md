<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/media/figfet-dark.svg">
    <img src="docs/media/figfet.svg" width="248" alt="FigFET">
  </picture>
</p>

<p align="center">
  <strong>Editable figures for integrated circuit papers</strong><br>
  An agent skill that turns circuits and data into grouped PowerPoint slides, vector PDFs and PNGs.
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
  <a href="gallery/IC-Paper-Figures.pdf">34 print proofs</a> &nbsp;·&nbsp;
  <a href="gallery/options/README.md">Layout options</a> &nbsp;·&nbsp;
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest">Downloads</a>
</p>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/workflow.png">
  <img src="docs/media/workflow.gif" width="100%" alt="A design brief feeds figure selection, symbols and print style. Layers of a stacked sensor assemble, pass through checks and revision, then export in three formats.">
</picture>

[Static view](docs/media/workflow.png) · [How the modules work](docs/workflow.md) · [Animation source](tools/demo.py)

## From pixel array to sampled voltage

> Draw a two-column figure of a stacked sensor. Explode the die stack on the left. Follow one 4T pixel to both column capacitors on the right and show when each capacitor samples the column voltage.

[![Exploded sensor stack, four-transistor pixel and correlated double sampling](examples/imager.png)](examples/imager.pdf)

[Edit the PPTX](examples/imager.pptx) · [Vector PDF](examples/imager.pdf) · [Generator](skills/ic-paper-figures/scripts/imager.py) · [Sensors and layout](gallery/physical.md)

Orange identifies the reset sample and blue the signal sample. Follow either switch to its timing window and the voltage it captures. The die layers, transistor groups and timing traces can all be edited independently in PowerPoint.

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

[All collections](gallery/README.md) · [Featured RF receiver](examples/quadrature.pdf) · [Choose a figure by topic](skills/ic-paper-figures/references/briefs.md)

Each drawing includes an editable slide, vector proof, PNG and generator. The examples use analytical models or synthetic data.

| [Data converters](gallery/converters.md) | [Analog and RF circuits](gallery/analog.md) |
|:---|:---|
| [![Differential SAR conversion](docs/media/collections/converters.png)](gallery/converters.md) | [![Charge-pump PLL and edge alignment](docs/media/collections/analog.png)](gallery/analog.md) |
| **7 figures** · SAR switching, comparison, pipelining and charge injection | **7 figures** · PLL timing, I/Q imbalance, CMFB, filtering and compensation |

| [Power management](gallery/power.md) | [Performance and statistics](gallery/results.md) |
|:---|:---|
| [![Ripple cancellation in a two-phase buck](docs/media/collections/power.png)](gallery/power.md) | [![Timing margin of a 112 Gb/s PAM4 link](docs/media/collections/results.png)](gallery/results.md) |
| **6 figures** · Interleaving, hybrid conversion, dead time and LDO response | **8 figures** · PAM4, spectral purity, settling, variation and power budgets |

| [Sensors and layout](gallery/physical.md) | [Digital timing and symbols](gallery/library.md) |
|:---|:---|
| [![Stacked CMOS sensor and correlated double sampling](docs/media/collections/physical.png)](gallery/physical.md) | [![Transmission gates and a positive-edge register](docs/media/collections/library.png)](gallery/library.md) |
| **3 figures** · Stacked dies, device cross-sections and capacitor matching | **3 figures** · Registers, reusable device symbols and annotation weights |

## Run without an agent

From the repository root, [set up Python and the renderer](docs/setup.md), then run the following commands. Omit `--render` to build only the editable decks and review sheet.

```sh
python skills/ic-paper-figures/scripts/studio.py --list
python skills/ic-paper-figures/scripts/studio.py build/adc --only performance --variants --render
```

Open `build/adc/compare.pptx`. Each option also has its own clean slide. The CLI includes three-layout presets for ADC performance and LDO node responses. For other figures the agent constructs alternatives with the [drawing primitives and review tool](skills/ic-paper-figures/references/briefs.md#compare-layouts).

## Check a figure before submission

- **Connections.** Inspect the [pin and polarity rules](skills/ic-paper-figures/references/circuits.md). The inspector checks for a visible wire at each standard MOS gate. Six examples provide orthogonal wire maps. The checker detects breaks, shorts and missing junctions against declared pins. Verify the source circuit and operating states independently.
- **Print size.** Use the [geometry and color guide](skills/ic-paper-figures/references/style.md) at the actual inclusion width. The default decks use a 2× editing canvas. The [proof book](gallery/IC-Paper-Figures.pdf) places the examples at 177.8 mm.
- **Evidence.** Supply the raw values and test conditions for quantitative plots. The [results guide](skills/ic-paper-figures/references/results.md) distinguishes conceptual waveforms from numerical claims.

[Development and tests](CONTRIBUTING.md) · [Planning evaluation](evals/README.md) · [Citation](CITATION.cff) · [MIT license](LICENSE)
