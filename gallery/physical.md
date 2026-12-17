# Device structure and layout · 器件与版图

[Home](../README.md) · [中文首页](../README.zh-CN.md) · [PDF](IC-Paper-Figures.pdf)

[Data converters](converters.md) · [Analog circuits](analog.md) · [Power management](power.md) · [Performance and statistics](results.md) · **Device structure and layout** · [Reusable symbols and annotations](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category physical
```

Original illustrative circuits and synthetic or analytical data. All diagrams use editable PowerPoint objects.<br>
所有示例均为原创，使用解析模型或合成数据，预览来自同一份可编辑源文件。

## Photodiode and transimpedance readout · 光电二极管截面与跨阻读出

![Photodiode and transimpedance readout](../examples/section.png)

[PowerPoint](../examples/section.pptx) · [PDF](../examples/section.pdf) · [PNG](../examples/section.png) · [section source](../skills/ic-paper-figures/scripts/section_view.py)

Separate carrier motion from conventional current. Link each physical terminal to the small-signal or DC equivalent.<br>
区分载流子运动和常规电流方向，对照两端偏置、结电容与读出路径。

## Floorplan and capacitor matching · 芯片规划与电容匹配

![Floorplan and capacitor matching](../examples/matching.png)

[PowerPoint](../examples/matching.pptx) · [PDF](../examples/matching.pdf) · [PNG](../examples/matching.png) · [matching source](../skills/ic-paper-figures/scripts/matching.py)

Compare adjacent banks and a common-centroid arrangement at 10 µm pitch. This is conceptual geometry.<br>
示意规划图按 10 µm 节距比较相邻阵列与共质心排布，不代表实际流片。

[Data converters](converters.md) · [Analog circuits](analog.md) · [Power management](power.md) · [Performance and statistics](results.md) · **Device structure and layout** · [Reusable symbols and annotations](library.md)
