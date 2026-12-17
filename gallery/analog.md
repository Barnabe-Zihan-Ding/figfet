# Analog circuits · 模拟电路

[Home](../README.md) · [中文首页](../README.zh-CN.md) · [PDF](IC-Paper-Figures.pdf)

[Data converters](converters.md) · **Analog circuits** · [Power management](power.md) · [Performance and statistics](results.md) · [Device structure and layout](physical.md) · [Reusable symbols and annotations](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category analog
```

Original illustrative circuits and synthetic or analytical data. All diagrams use editable PowerPoint objects.<br>
所有示例均为原创，使用解析模型或合成数据，预览来自同一份可编辑源文件。

## Folded cascode and common-mode feedback · 全差分折叠共源共栅与共模反馈

![Folded cascode and common-mode feedback](../examples/amplifier.png)

[PowerPoint](../examples/amplifier.pptx) · [PDF](../examples/amplifier.pdf) · [PNG](../examples/amplifier.png) · [amplifier source](../skills/ic-paper-figures/scripts/amplifier.py) · [Pin map](../examples/amplifier.json)

Follow the output average into the error amplifier and back to the two sink gates.<br>
从输出平均值沿误差放大器追到两个电流下拉管的栅极。

## Differential active-RC low-pass filter · 差分有源 RC 滤波器

![Differential active-RC low-pass filter](../examples/filter.png)

[PowerPoint](../examples/filter.pptx) · [PDF](../examples/filter.pdf) · [PNG](../examples/filter.png) · [filter source](../skills/ic-paper-figures/scripts/filter_response.py)

Each thick return arrow follows one feedback branch. The transfer uses ideal differential gain and matched components.<br>
粗箭头分别沿两条闭环路径返回。右侧为理想放大器与匹配元件下的差模频响。

## Offset cancellation · 斩波放大器失调抵消

![Offset cancellation](../examples/chopper.png)

[PowerPoint](../examples/chopper.pptx) · [PDF](../examples/chopper.pdf) · [PNG](../examples/chopper.png) · [chopper source](../skills/ic-paper-figures/scripts/chopper.py)

The two phases reverse a constant offset. Changing duty away from 50% leaves a predictable DC error.<br>
比较直通和交叉两种状态，沿占空比偏差读出残余失调。

## Miller-compensated two-stage OTA · 两级 OTA 与米勒补偿

![Miller-compensated two-stage OTA](../examples/ota.png)

[PowerPoint](../examples/ota.pptx) · [PDF](../examples/ota.pdf) · [PNG](../examples/ota.png) · [ota source](../skills/ic-paper-figures/scripts/analog.py) · [Pin map](../examples/ota.json)

Read the same two high-impedance nodes in the transistor view, model and gain curves.<br>
在晶体管电路、两节点模型和幅频响应之间对照两个高阻节点。

## Current steering · 差分电流分配

![Current steering](../examples/pair.png)

[PowerPoint](../examples/pair.pptx) · [PDF](../examples/pair.pdf) · [PNG](../examples/pair.png) · [pair source](../skills/ic-paper-figures/scripts/draw_examples.py) · [Pin map](../examples/pair.json)

Both normalized weak-inversion branch currents share an ideal tail.<br>
用同一尾电流归一化弱反型差分对的两条支路。

[Data converters](converters.md) · **Analog circuits** · [Power management](power.md) · [Performance and statistics](results.md) · [Device structure and layout](physical.md) · [Reusable symbols and annotations](library.md)
