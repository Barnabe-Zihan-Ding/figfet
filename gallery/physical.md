# Sensors and layout

[Home](../README.md) · [All collections](README.md) · [Print proofs](IC-Paper-Figures.pdf) · [简体中文](../docs/zh-CN/gallery/physical.md)

[Data converters](converters.md) · [Analog and RF circuits](analog.md) · [Power management](power.md) · [Performance and statistics](results.md) · **Sensors and layout** · [Digital timing and symbols](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category physical
```

All drawings use editable PowerPoint groups. Values come from analytical models or synthetic examples.

## Stacked CMOS sensor and correlated double sampling

[![Stacked CMOS sensor and correlated double sampling](../examples/imager.png)](../examples/imager.pdf)

[PowerPoint](../examples/imager.pptx) · [PDF](../examples/imager.pdf) · [PNG](../examples/imager.png) · [imager source](../skills/ic-paper-figures/scripts/imager.py)

The selected pixel drives a column through its source follower. With SEL held high, the column samples the reset level before TX transfers charge, then samples the signal level. For full transfer and a linear follower, the difference equals the follower gain times the signal charge magnitude divided by the floating diffusion capacitance.

## Photodiode and transimpedance readout

[![Photodiode and transimpedance readout](../examples/section.png)](../examples/section.pdf)

[PowerPoint](../examples/section.pptx) · [PDF](../examples/section.pdf) · [PNG](../examples/section.png) · [section source](../skills/ic-paper-figures/scripts/section_view.py)

Separate carrier motion from conventional current. Link each physical terminal to the small-signal or DC equivalent.

## Floorplan and capacitor matching

[![Floorplan and capacitor matching](../examples/matching.png)](../examples/matching.pdf)

[PowerPoint](../examples/matching.pptx) · [PDF](../examples/matching.pdf) · [PNG](../examples/matching.png) · [matching source](../skills/ic-paper-figures/scripts/matching.py)

Compare adjacent banks and a common-centroid arrangement at 10 µm pitch. This is conceptual geometry.

[Data converters](converters.md) · [Analog and RF circuits](analog.md) · [Power management](power.md) · [Performance and statistics](results.md) · **Sensors and layout** · [Digital timing and symbols](library.md)
