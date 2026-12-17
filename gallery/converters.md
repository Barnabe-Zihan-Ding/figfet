# Data converters

[Home](../README.md) · [All collections](README.md) · [Print proofs](IC-Paper-Figures.pdf) · [简体中文](../docs/zh-CN/gallery/converters.md)

**Data converters** · [Analog and RF circuits](analog.md) · [Power management](power.md) · [Performance and statistics](results.md) · [Sensors and layout](physical.md) · [Digital timing and symbols](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category converters
```

All drawings use editable PowerPoint groups. Values come from analytical models or synthetic examples.

## First-order noise-shaping SAR

[![First-order noise-shaping SAR](../examples/ns_sar.png)](../examples/ns_sar.pdf)

[PowerPoint](../examples/ns_sar.pptx) · [PDF](../examples/ns_sar.pdf) · [PNG](../examples/ns_sar.png) · [ns_sar source](../skills/ic-paper-figures/scripts/ns_sar.py)

A 5-bit conversion starts at 21.10 LSB with 0.25 LSB of stored residue. The five comparisons give 10101. Subtract the code center of 21.50 LSB to recover the next residue of −0.15 LSB. The red squares and blue circles compare integrated error power with a white-error model. At OSR 16 the difference is 18.92 dB.

## Differential SAR conversion

[![Differential SAR conversion](../examples/adc_system.png)](../examples/adc_system.pdf)

[PowerPoint](../examples/adc_system.pptx) · [PDF](../examples/adc_system.pdf) · [PNG](../examples/adc_system.png) · [adc_system source](../skills/ic-paper-figures/scripts/adc_system.py)

Follow the two 32C arrays from the sampled 364 mV difference to code `101011`. The comparator samples on each rising edge. The first five decisions switch matched capacitor pairs on the falling edges. The inset resolves the last three comparisons.

## StrongARM latch and decision timing

[![StrongARM latch and decision timing](../examples/comparator.png)](../examples/comparator.pdf)

[PowerPoint](../examples/comparator.pptx) · [PDF](../examples/comparator.pdf) · [PNG](../examples/comparator.png) · [comparator source](../skills/ic-paper-figures/scripts/comparator.py) · [Pin map](../examples/comparator.json)

Match the stronger input branch to the first falling output. The sketch illustrates ordering without a calibrated time scale.

## SAR control and bit trials

[![SAR control and bit trials](../examples/sar.png)](../examples/sar.pdf)

[PowerPoint](../examples/sar.pptx) · [PDF](../examples/sar.pdf) · [PNG](../examples/sar.png) · [sar source](../skills/ic-paper-figures/scripts/converters.py)

Trace a six-bit conversion from a held voltage through the comparator decisions to the final code.

## Pipeline architecture and residue transfer

[![Pipeline architecture and residue transfer](../examples/pipeline.png)](../examples/pipeline.pdf)

[PowerPoint](../examples/pipeline.pptx) · [PDF](../examples/pipeline.pdf) · [PNG](../examples/pipeline.png) · [pipeline source](../skills/ic-paper-figures/scripts/converters.py)

Follow the same sample across eight 1.5-bit stages. At an input of +0.41 the first residue is −0.18. Align each subcode with the 2-bit flash result before combining them into the 10-bit output 721.

## Two-phase multiplying DAC

[![Two-phase multiplying DAC](../examples/mdac.png)](../examples/mdac.pdf)

[PowerPoint](../examples/mdac.pptx) · [PDF](../examples/mdac.pdf) · [PNG](../examples/mdac.png) · [mdac source](../skills/ic-paper-figures/scripts/mdac.py)

Compare switch positions at the same coordinates. Follow both threshold decisions to one reference switch.

## Acquisition time

[![Acquisition time](../examples/sampler.png)](../examples/sampler.pdf)

[PowerPoint](../examples/sampler.pptx) · [PDF](../examples/sampler.pdf) · [PNG](../examples/sampler.png) · [sampler source](../skills/ic-paper-figures/scripts/draw_examples.py) · [Pin map](../examples/sampler.json)

The analytic first-order curve reaches 90% after ln(10) time constants.

## Sampling switch turn-off

[![Sampling switch turn-off](../examples/charge.png)](../examples/charge.pdf)

[PowerPoint](../examples/charge.pptx) · [PDF](../examples/charge.pdf) · [PNG](../examples/charge.png) · [charge source](../skills/ic-paper-figures/scripts/charge.py)

Read the held-voltage step from left to right. The middle panel tracks channel charge. The last panel uses only the remaining gate swing after the node floats. The three voltage steps share a vertical scale.

**Data converters** · [Analog and RF circuits](analog.md) · [Power management](power.md) · [Performance and statistics](results.md) · [Sensors and layout](physical.md) · [Digital timing and symbols](library.md)
