# Digital timing and symbols

[Home](../README.md) · [All collections](README.md) · [Print proofs](FigFET-gallery.pdf) · [简体中文](../docs/zh-CN/gallery/library.md)

[Data converters](converters.md) · [Analog and RF circuits](analog.md) · [Power management](power.md) · [Performance and statistics](results.md) · [Sensors and layout](physical.md) · **Digital timing and symbols**

```sh
python skills/figfet/scripts/studio.py build --category library
```

All drawings use editable PowerPoint groups. The examples use analytic models, synthetic data or illustrative ngspice runs.

## 6T SRAM stability, readout and write timing

[![6T SRAM stability, readout and write timing](../examples/sram.png)](../examples/sram.pdf)

[PowerPoint](../examples/sram.pptx) · [PDF](../examples/sram.pdf) · [PNG](../examples/sram.png) · [sram source](../skills/figfet/scripts/sram.py)

The largest squares show 354 mV hold and 178 mV read margins for a matched square-law cell. For the DC read test both lines stay high. In the timing panel they float after precharge, develop a differential signal and then receive the write data.

## Dual-supply level shifter and edge delay

[![Dual-supply level shifter and edge delay](../examples/shifter.png)](../examples/shifter.pdf)

[PowerPoint](../examples/shifter.pptx) · [PDF](../examples/shifter.pdf) · [PNG](../examples/shifter.png) · [Source](../skills/figfet/scripts/shifter.py) · [SPICE](../skills/figfet/scripts/shifter.cir) · [Pin map](../examples/shifter.json)

Follow the 0.9 V input through the cross-coupled PMOS pair to the 1.8 V output. At 20 fF the simulated rising and falling delays are 62.9 ps and 196.5 ps, measured at half of each local supply. The node sketches use the same rising-edge samples as the full traces.

## Transmission gates and a positive-edge register

[![Transmission gates and a positive-edge register](../examples/register.png)](../examples/register.pdf)

[PowerPoint](../examples/register.pptx) · [PDF](../examples/register.pdf) · [PNG](../examples/register.png) · [register source](../skills/figfet/scripts/register.py)

Match the expanded transistor pair to the four star symbols. The bubble marks the PMOS control. Swapping the two clock connections interchanges track and hold. Follow the two feedback loops to see why the master holds as the slave opens. The four rising edges capture `1, 0, 0, 1`. Complementary clocks are ideal and delays are illustrative.

## Device library

[![Device library](../examples/symbols.png)](../examples/symbols.pdf)

[PowerPoint](../examples/symbols.pptx) · [PDF](../examples/symbols.pdf) · [PNG](../examples/symbols.png) · [symbols source](../skills/figfet/scripts/symbols.py)

Copy a grouped device or reuse its geometry and terminal anchors in code.

## Annotation weights at print size

[![Annotation weights at print size](../examples/notation.png)](../examples/notation.pdf)

[PowerPoint](../examples/notation.pptx) · [PDF](../examples/notation.pdf) · [PNG](../examples/notation.png) · [notation source](../skills/figfet/scripts/notation.py)

A 177.8 mm proof of the line hierarchy. Paste an arrow, status mark or interval band into a drawing at the same scale.

[Data converters](converters.md) · [Analog and RF circuits](analog.md) · [Power management](power.md) · [Performance and statistics](results.md) · [Sensors and layout](physical.md) · **Digital timing and symbols**
