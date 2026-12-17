# FigFET gallery

[Home](../README.md) · [42 proofs](FigFET-gallery.pdf) · [Compare layouts](options/README.md) · [简体中文](../docs/zh-CN/gallery/README.md)

## From I/Q imbalance to image rejection

One operating point connects all four panels. Follow the gain and phase errors in the Q path to the residual vector. Compare the resulting carrier separation in the synthetic spectrum with the marked point on the rejection map.

[![Image rejection in a low-IF receiver](../examples/quadrature.png)](../examples/quadrature.pdf)

[Edit the PPTX](../examples/quadrature.pptx) · [Vector PDF](../examples/quadrature.pdf) · [Source](../skills/figfet/scripts/quadrature.py) · [Analog and RF collection](analog.md)

## Six collections

| [Data converters](converters.md) | [Analog and RF circuits](analog.md) |
|:---|:---|
| [![Noise-shaping SAR](../docs/media/collections/converters.png)](converters.md) | [![Cross-coupled LC oscillator](../docs/media/collections/analog.png)](analog.md) |
| **8 figures** · Noise shaping, SAR switching, pipelines and sampling | **11 figures** · Oscillators, mixers, Class-AB drive, references and PLLs |

| [Power management](power.md) | [Performance and statistics](results.md) |
|:---|:---|
| [![Interleaved hybrid converter](../docs/media/collections/power.png)](power.md) | [![112 Gb/s PAM4 eye](../docs/media/collections/results.png)](results.md) |
| **7 figures** · Interleaving, hybrid conversion, dead time and LDO response | **8 figures** · PAM4, spectral purity, settling, variation and power budgets |

| [Sensors and layout](physical.md) | [Digital timing and symbols](library.md) |
|:---|:---|
| [![4T pixel and column sampling](../docs/media/collections/physical.png)](physical.md) | [![6T SRAM cell and noise margins](../docs/media/collections/library.png)](library.md) |
| **3 figures** · Stacked dies, device cross-sections and capacitor matching | **5 figures** · SRAM, level shifting, registers, symbols and annotations |

Each figure includes a grouped PPTX, vector PDF, PNG and generator. Values come from analytical models, synthetic data or illustrative ngspice runs. To make your own, see [choosing a figure](../skills/figfet/references/briefs.md) and [setup](../docs/setup.md).
