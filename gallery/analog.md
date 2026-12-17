# Analog and RF circuits

[Home](../README.md) · [All collections](README.md) · [Print proofs](IC-Paper-Figures.pdf) · [简体中文](../docs/zh-CN/gallery/analog.md)

[Data converters](converters.md) · **Analog and RF circuits** · [Power management](power.md) · [Performance and statistics](results.md) · [Sensors and layout](physical.md) · [Digital timing and symbols](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category analog
```

All drawings use editable PowerPoint groups. Values come from analytical models or synthetic examples.

## LC oscillator tuning and phase noise

[![LC oscillator tuning and phase noise](../examples/vco.png)](../examples/vco.pdf)

[PowerPoint](../examples/vco.pptx) · [PDF](../examples/vco.pdf) · [PNG](../examples/vco.png) · [vco source](../skills/ic-paper-figures/scripts/vco.py)

The selected capacitor bank and tuning voltage set the 4.983 GHz carrier. Follow the red and blue node voltages to the complementary branch currents. The separate phase-noise model integrates from 100 kHz to 10 MHz.

## Differential Class-AB OTA and load drive

[![Differential Class-AB OTA and load drive](../examples/class_ab.png)](../examples/class_ab.pdf)

[PowerPoint](../examples/class_ab.pptx) · [PDF](../examples/class_ab.pdf) · [PNG](../examples/class_ab.png) · [class_ab source](../skills/ic-paper-figures/scripts/class_ab.py)

At 4 ns the sourcing and sinking devices each conduct 120 µA, four times the 30 µA idle current. The output-cell model uses prescribed complementary gate voltages. The common-mode sensing path is shown separately from the differential load response.

## Charge-pump PLL and edge alignment

[![Charge-pump PLL and edge alignment](../examples/pll.png)](../examples/pll.pdf)

[PowerPoint](../examples/pll.pptx) · [PDF](../examples/pll.pdf) · [PNG](../examples/pll.png) · [pll source](../skills/ic-paper-figures/scripts/pll.py)

Read the bottom panels against the same PFD and loop filter. A leading reference sources charge and a leading feedback edge removes it. Aligned edges still produce reset pulses. Equal pump currents cancel during their overlap.

## Image rejection in a low-IF receiver

[![Image rejection in a low-IF receiver](../examples/quadrature.png)](../examples/quadrature.pdf)

[PowerPoint](../examples/quadrature.pptx) · [PDF](../examples/quadrature.pdf) · [PNG](../examples/quadrature.png) · [quadrature source](../skills/ic-paper-figures/scripts/quadrature.py)

A 2400 MHz LO translates the 2408 MHz carrier to +8 MHz. A −1 dB gain error and 8° phase error in Q leave an image at −8 MHz. The vector model predicts 20.86 dB of rejection. The two carrier bins in a synthetic 2048-point complex FFT differ by 20.88 dB.

## Folded cascode and common-mode feedback

[![Folded cascode and common-mode feedback](../examples/amplifier.png)](../examples/amplifier.pdf)

[PowerPoint](../examples/amplifier.pptx) · [PDF](../examples/amplifier.pdf) · [PNG](../examples/amplifier.png) · [amplifier source](../skills/ic-paper-figures/scripts/amplifier.py) · [Pin map](../examples/amplifier.json)

Follow the output average into the error amplifier and back to the two sink gates.

## Differential active-RC low-pass filter

[![Differential active-RC low-pass filter](../examples/filter.png)](../examples/filter.pdf)

[PowerPoint](../examples/filter.pptx) · [PDF](../examples/filter.pdf) · [PNG](../examples/filter.png) · [filter source](../skills/ic-paper-figures/scripts/filter_response.py)

Each thick return arrow follows one feedback branch. The transfer uses ideal differential gain and matched components.

## Offset cancellation

[![Offset cancellation](../examples/chopper.png)](../examples/chopper.pdf)

[PowerPoint](../examples/chopper.pptx) · [PDF](../examples/chopper.pdf) · [PNG](../examples/chopper.png) · [chopper source](../skills/ic-paper-figures/scripts/chopper.py)

The two phases reverse a constant offset. Changing duty away from 50% leaves a predictable DC error.

## Miller-compensated two-stage OTA

[![Miller-compensated two-stage OTA](../examples/ota.png)](../examples/ota.pdf)

[PowerPoint](../examples/ota.pptx) · [PDF](../examples/ota.pdf) · [PNG](../examples/ota.png) · [ota source](../skills/ic-paper-figures/scripts/analog.py) · [Pin map](../examples/ota.json)

The first-stage node drives M6 and one plate of the Miller capacitor. Moving from 0 to 2 pF shifts the lower pole from 636.6 to 15.1 kHz and the upper pole from 7.96 to 29.50 MHz in the two-node model.

## Current steering

[![Current steering](../examples/pair.png)](../examples/pair.pdf)

[PowerPoint](../examples/pair.pptx) · [PDF](../examples/pair.pdf) · [PNG](../examples/pair.png) · [pair source](../skills/ic-paper-figures/scripts/draw_examples.py) · [Pin map](../examples/pair.json)

Both normalized weak-inversion branch currents share an ideal tail.

[Data converters](converters.md) · **Analog and RF circuits** · [Power management](power.md) · [Performance and statistics](results.md) · [Sensors and layout](physical.md) · [Digital timing and symbols](library.md)
