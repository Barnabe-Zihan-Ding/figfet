# Performance and statistics

[Home](../README.md) · [All collections](README.md) · [Print proofs](IC-Paper-Figures.pdf) · [简体中文](../docs/zh-CN/gallery/results.md)

[Data converters](converters.md) · [Analog and RF circuits](analog.md) · [Power management](power.md) · **Performance and statistics** · [Sensors and layout](physical.md) · [Digital timing and symbols](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category results
```

All drawings use editable PowerPoint groups. Values come from analytical models or synthetic examples.

## Timing margin of a 112 Gb/s PAM4 link

[![Timing margin of a 112 Gb/s PAM4 link](../examples/link.png)](../examples/link.pdf)

[PowerPoint](../examples/link.pptx) · [PDF](../examples/link.pdf) · [PNG](../examples/link.png) · [link source](../skills/ic-paper-figures/scripts/link.py)

Read the eye and the 32,768-sample histogram on the same voltage scale. The model integrates voltage noise and timing jitter to estimate rare errors independently of the displayed traces. At a bit error rate of 10⁻⁶ and 24 mUI rms jitter, the opening is 0.581 UI, or 10.37 ps at 56 GBd.

## Static and dynamic ADC tests

[![Static and dynamic ADC tests](../examples/performance.png)](../examples/performance.pdf)

[PowerPoint](../examples/performance.pptx) · [PDF](../examples/performance.pdf) · [PNG](../examples/performance.png) · [performance source](../skills/ic-paper-figures/scripts/performance.py)

One synthetic transfer curve determines the static errors and the quantization in all 15 coherent spectral tests.

## RC oscillator start-up and timing detail

[![RC oscillator start-up and timing detail](../examples/scope.png)](../examples/scope.pdf)

[PowerPoint](../examples/scope.pptx) · [PDF](../examples/scope.pdf) · [PNG](../examples/scope.png) · [scope source](../skills/ic-paper-figures/scripts/scope_view.py)

Trace the same capacitor voltage, current and clock edges through both windows.

## LDO load application and release

[![LDO load application and release](../examples/settling.png)](../examples/settling.pdf)

[PowerPoint](../examples/settling.pptx) · [PDF](../examples/settling.pdf) · [PNG](../examples/settling.png) · [settling source](../skills/ic-paper-figures/scripts/settling.py)

Read the peak from the old operating point and recovery from ramp completion to final entry into the new band.

## Reference voltage across corners and mismatch

[![Reference voltage across corners and mismatch](../examples/variation.png)](../examples/variation.pdf)

[PowerPoint](../examples/variation.pptx) · [PDF](../examples/variation.pdf) · [PNG](../examples/variation.png) · [variation source](../skills/ic-paper-figures/scripts/variation.py)

Compare box temperature coefficients. The histogram retains all 1,000 synthetic samples including both tails.

## Settling surface and bias selection

[![Settling surface and bias selection](../examples/design_map.png)](../examples/design_map.pdf)

[PowerPoint](../examples/design_map.pptx) · [PDF](../examples/design_map.pdf) · [PNG](../examples/design_map.png) · [design_map source](../skills/ic-paper-figures/scripts/design_map.py)

Read the 60 ns limit from three load slices through the same surface.

## Efficiency gain and loss components

[![Efficiency gain and loss components](../examples/losses.png)](../examples/losses.pdf)

[PowerPoint](../examples/losses.pptx) · [PDF](../examples/losses.pdf) · [PNG](../examples/losses.png) · [losses source](../skills/ic-paper-figures/scripts/results.py) · [Data](../examples/losses.csv)

The same load links the absolute efficiencies, their difference in percentage points and the component totals in mW.

## SAR ADC power and active area

[![SAR ADC power and active area](../examples/budget.png)](../examples/budget.pdf)

[PowerPoint](../examples/budget.pptx) · [PDF](../examples/budget.pdf) · [PNG](../examples/budget.png) · [budget source](../skills/ic-paper-figures/scripts/budget.py) · [Data](../examples/budget.csv)

Both rings follow the same block order. Compare the filled power marker with the hollow area marker on each row. Their horizontal separation measures the difference in percentage points. Total active power is 820 µW and area is 0.084 mm².

[Data converters](converters.md) · [Analog and RF circuits](analog.md) · [Power management](power.md) · **Performance and statistics** · [Sensors and layout](physical.md) · [Digital timing and symbols](library.md)
