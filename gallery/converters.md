# Data converters · 数据转换

[Home](../README.md) · [中文首页](../README.zh-CN.md) · [PDF](IC-Paper-Figures.pdf)

**Data converters** · [Analog circuits](analog.md) · [Power management](power.md) · [Performance and statistics](results.md) · [Device structure and layout](physical.md) · [Reusable symbols and annotations](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category converters
```

Original illustrative circuits and synthetic or analytical data. All diagrams use editable PowerPoint objects.<br>
所有示例均为原创，使用解析模型或合成数据，预览来自同一份可编辑源文件。

## StrongARM latch and decision timing · 动态比较器与判决时序

![StrongARM latch and decision timing](../examples/comparator.png)

[PowerPoint](../examples/comparator.pptx) · [PDF](../examples/comparator.pdf) · [PNG](../examples/comparator.png) · [comparator source](../skills/ic-paper-figures/scripts/comparator.py) · [Pin map](../examples/comparator.json)

Match the stronger input branch to the first falling output. The sketch illustrates ordering without a calibrated time scale.<br>
沿较强放电支路找到先翻转的输出。右图给出判决先后关系，横轴无绝对时间刻度。

## SAR control and bit trials · 逐次逼近判决流程与逐位试探

![SAR control and bit trials](../examples/sar.png)

[PowerPoint](../examples/sar.pptx) · [PDF](../examples/sar.pdf) · [PNG](../examples/sar.png) · [sar source](../skills/ic-paper-figures/scripts/converters.py)

Trace a six-bit conversion from a held voltage through the comparator decisions to the final code.<br>
从保持电压出发，按比较器判决核对六位试探值和最终码字。

## Pipeline architecture and residue transfer · 流水线架构与余量传递

![Pipeline architecture and residue transfer](../examples/pipeline.png)

[PowerPoint](../examples/pipeline.pptx) · [PDF](../examples/pipeline.pdf) · [PNG](../examples/pipeline.png) · [pipeline source](../skills/ic-paper-figures/scripts/converters.py)

Connect stage boundaries to the piecewise transfer of the 1.5-bit stage.<br>
从级间边界读到单级的分段传递关系。

## Two-phase multiplying DAC · 两相 MDAC 与参考选择

![Two-phase multiplying DAC](../examples/mdac.png)

[PowerPoint](../examples/mdac.pptx) · [PDF](../examples/mdac.pdf) · [PNG](../examples/mdac.png) · [mdac source](../skills/ic-paper-figures/scripts/mdac.py)

Compare switch positions at the same coordinates. Follow both threshold decisions to one reference switch.<br>
两相保持相同的器件坐标。沿两个比较器的输出核对参考选择和电荷守恒。

## Acquisition time · 采样与建立时间

![Acquisition time](../examples/sampler.png)

[PowerPoint](../examples/sampler.pptx) · [PDF](../examples/sampler.pdf) · [PNG](../examples/sampler.png) · [sampler source](../skills/ic-paper-figures/scripts/draw_examples.py) · [Pin map](../examples/sampler.json)

The analytic first-order curve reaches 90% after ln(10) time constants.<br>
用一阶解析响应核对达到 90% 所需的时间。

## Sampling switch turn-off · 采样开关关断

![NMOS turn-off with charge injection and clock feedthrough](../examples/charge.png)

[PowerPoint](../examples/charge.pptx) · [PDF](../examples/charge.pdf) · [PNG](../examples/charge.png) · [charge source](../skills/ic-paper-figures/scripts/charge.py)

Read the held-voltage step from left to right. The middle panel tracks channel charge. The last panel uses only the remaining gate swing after the node floats. The three voltage steps share a vertical scale.<br>
左图显示保持电压的总跳变，中图展示沟道电荷分配，右图只取节点浮置后的剩余栅压变化。三处电压跳变使用同一纵轴比例。

**Data converters** · [Analog circuits](analog.md) · [Power management](power.md) · [Performance and statistics](results.md) · [Device structure and layout](physical.md) · [Reusable symbols and annotations](library.md)
