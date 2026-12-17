# Power management

[Home](../README.md) · [All collections](README.md) · [Print proofs](IC-Paper-Figures.pdf) · [简体中文](../docs/zh-CN/gallery/power.md)

[Data converters](converters.md) · [Analog and RF circuits](analog.md) · **Power management** · [Performance and statistics](results.md) · [Sensors and layout](physical.md) · [Digital timing and symbols](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category power
```

All drawings use editable PowerPoint groups. Values come from analytical models or synthetic examples.

## Ripple cancellation in a two-phase buck

[![Ripple cancellation in a two-phase buck](../examples/interleaved.png)](../examples/interleaved.pdf)

[PowerPoint](../examples/interleaved.pptx) · [PDF](../examples/interleaved.pdf) · [PNG](../examples/interleaved.png) · [interleaved source](../skills/ic-paper-figures/scripts/interleaved.py)

Each current keeps its color through both switching states. With equal uncoupled inductors, continuous conduction, 50% duty and a half-period phase shift, the two ideal ripple currents cancel. The model neglects dead time.

## Two-output hybrid converter

[![Two-output hybrid converter](../examples/hybrid.png)](../examples/hybrid.pdf)

[PowerPoint](../examples/hybrid.pptx) · [PDF](../examples/hybrid.pdf) · [PNG](../examples/hybrid.png) · [hybrid source](../skills/ic-paper-figures/scripts/power.py)

A 2:1 switched-capacitor divider feeds independently regulated buck cells.

## Energy transfer and ripple

[![Energy transfer and ripple](../examples/buck.png)](../examples/buck.pdf)

[PowerPoint](../examples/buck.pptx) · [PDF](../examples/buck.pdf) · [PNG](../examples/buck.png) · [buck source](../skills/ic-paper-figures/scripts/power.py)

Follow the colored current paths into the two slopes of one switching period.

## Gate overlap and dead time

[![Gate overlap and dead time](../examples/interlock.png)](../examples/interlock.pdf)

[PowerPoint](../examples/interlock.pptx) · [PDF](../examples/interlock.pdf) · [PNG](../examples/interlock.png) · [interlock source](../skills/ic-paper-figures/scripts/interlock.py)

Compare ideal active-high commands for positive inductor current. The check means only that the commands do not overlap.

## PMOS low-dropout regulator

[![PMOS low-dropout regulator](../examples/ldo.png)](../examples/ldo.pdf)

[PowerPoint](../examples/ldo.pptx) · [PDF](../examples/ldo.pdf) · [PNG](../examples/ldo.png) · [ldo source](../skills/ic-paper-figures/scripts/power.py)

Verify feedback polarity and relate a load step to a normalized critically damped response.

## Load pulse at the regulator nodes

[![Load pulse at the regulator nodes](../examples/ldo_nodes.png)](../examples/ldo_nodes.pdf)

[PowerPoint](../examples/ldo_nodes.pptx) · [PDF](../examples/ldo_nodes.pdf) · [PNG](../examples/ldo_nodes.png) · [ldo_nodes source](../skills/ic-paper-figures/scripts/ldo_nodes.py) · [Pin map](../examples/ldo_nodes.json) · [Three layouts](options/README.md)

The orange load pulse lowers the sensed voltage. The error amplifier pulls the PMOS gate down and the pass current increases. Small traces show the direction of change on a common normalized time interval.

[Data converters](converters.md) · [Analog and RF circuits](analog.md) · **Power management** · [Performance and statistics](results.md) · [Sensors and layout](physical.md) · [Digital timing and symbols](library.md)
