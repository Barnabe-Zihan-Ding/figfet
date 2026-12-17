# 模拟与射频电路

[首页](../../../README.zh-CN.md) · [全部分类](README.md) · [矢量图册](../../../gallery/IC-Paper-Figures.pdf) · [English](../../../gallery/analog.md)

[数据转换器](converters.md) · **模拟与射频电路** · [电源管理](power.md) · [性能结果与统计](results.md) · [传感器与版图](physical.md) · [数字时序与器件符号](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category analog
```

所有图都可在 PowerPoint 中分组编辑。示例采用解析模型或合成数据。

## 电荷泵锁相环与边沿对齐

[![电荷泵锁相环与边沿对齐](../../../examples/pll.png)](../../../examples/pll.pdf)

[可编辑 PPTX](../../../examples/pll.pptx) · [PDF](../../../examples/pll.pdf) · [PNG](../../../examples/pll.png) · [生成代码](../../../skills/ic-paper-figures/scripts/pll.py)

下方三组波形对应同一鉴频鉴相器和环路滤波器。参考边沿超前时注入电荷，反馈边沿超前时抽走电荷。边沿对齐后仍有复位脉冲，理想匹配的两路电流在重叠区间内抵消。

## 低中频接收机的镜像抑制

[![低中频接收机的镜像抑制](../../../examples/quadrature.png)](../../../examples/quadrature.pdf)

[可编辑 PPTX](../../../examples/quadrature.pptx) · [PDF](../../../examples/quadrature.pdf) · [PNG](../../../examples/quadrature.png) · [生成代码](../../../skills/ic-paper-figures/scripts/quadrature.py)

2400 MHz 本振把 2408 MHz 载波搬移到 +8 MHz。Q 路存在 −1 dB 增益误差和 8° 相位误差，因而在 −8 MHz 留下镜像。相量模型给出 20.86 dB 的抑制比，合成数据的 2048 点复数 FFT 中两载波频点相差 20.88 dB。

## 全差分折叠共源共栅与共模反馈

[![全差分折叠共源共栅与共模反馈](../../../examples/amplifier.png)](../../../examples/amplifier.pdf)

[可编辑 PPTX](../../../examples/amplifier.pptx) · [PDF](../../../examples/amplifier.pdf) · [PNG](../../../examples/amplifier.png) · [生成代码](../../../skills/ic-paper-figures/scripts/amplifier.py) · [引脚表](../../../examples/amplifier.json)

从输出平均值沿误差放大器追到两个电流下拉管的栅极。

## 差分有源 RC 滤波器

[![差分有源 RC 滤波器](../../../examples/filter.png)](../../../examples/filter.pdf)

[可编辑 PPTX](../../../examples/filter.pptx) · [PDF](../../../examples/filter.pdf) · [PNG](../../../examples/filter.png) · [生成代码](../../../skills/ic-paper-figures/scripts/filter_response.py)

粗箭头分别沿两条闭环路径返回。右侧为理想放大器与匹配元件下的差模频响。

## 斩波放大器失调抵消

[![斩波放大器失调抵消](../../../examples/chopper.png)](../../../examples/chopper.pdf)

[可编辑 PPTX](../../../examples/chopper.pptx) · [PDF](../../../examples/chopper.pdf) · [PNG](../../../examples/chopper.png) · [生成代码](../../../skills/ic-paper-figures/scripts/chopper.py)

比较直通和交叉两种状态，沿占空比偏差读出残余失调。

## 两级 OTA 与米勒补偿

[![两级 OTA 与米勒补偿](../../../examples/ota.png)](../../../examples/ota.pdf)

[可编辑 PPTX](../../../examples/ota.pptx) · [PDF](../../../examples/ota.pdf) · [PNG](../../../examples/ota.png) · [生成代码](../../../skills/ic-paper-figures/scripts/analog.py) · [引脚表](../../../examples/ota.json)

在晶体管电路、两节点模型和幅频响应之间对照两个高阻节点。

## 差分电流分配

[![差分电流分配](../../../examples/pair.png)](../../../examples/pair.pdf)

[可编辑 PPTX](../../../examples/pair.pptx) · [PDF](../../../examples/pair.pdf) · [PNG](../../../examples/pair.png) · [生成代码](../../../skills/ic-paper-figures/scripts/draw_examples.py) · [引脚表](../../../examples/pair.json)

用同一尾电流归一化弱反型差分对的两条支路。

[数据转换器](converters.md) · **模拟与射频电路** · [电源管理](power.md) · [性能结果与统计](results.md) · [传感器与版图](physical.md) · [数字时序与器件符号](library.md)
