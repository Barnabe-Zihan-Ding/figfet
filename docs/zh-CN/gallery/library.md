# 数字时序与器件符号

[首页](../../../README.zh-CN.md) · [全部分类](README.md) · [矢量图册](../../../gallery/FigFET-gallery.pdf) · [English](../../../gallery/library.md)

[数据转换器](converters.md) · [模拟与射频电路](analog.md) · [电源管理](power.md) · [性能结果与统计](results.md) · [传感器与版图](physical.md) · **数字时序与器件符号**

```sh
python skills/figfet/scripts/studio.py build --category library
```

所有图都可在 PowerPoint 中分组编辑。示例采用解析模型、合成数据或教学电路的 ngspice 仿真。

## 6T SRAM 稳定性与读写时序

[![6T SRAM 稳定性与读写时序](../../../examples/sram.png)](../../../examples/sram.pdf)

[可编辑 PPTX](../../../examples/sram.pptx) · [PDF](../../../examples/sram.pdf) · [PNG](../../../examples/sram.png) · [生成代码](../../../skills/figfet/scripts/sram.py)

匹配的平方律模型给出保持和读取时的静态噪声容限，分别为 354 mV 和 178 mV。直流读测试将两条位线钳在高电平。时序图中预充后位线浮置，读出差分信号，再由写驱动器施加数据。

## 双电源电平转换器与边沿延迟

[![双电源电平转换器与边沿延迟](../../../examples/shifter.png)](../../../examples/shifter.pdf)

[PowerPoint](../../../examples/shifter.pptx) · [PDF](../../../examples/shifter.pdf) · [PNG](../../../examples/shifter.png) · [源码](../../../skills/figfet/scripts/shifter.py) · [网表](../../../skills/figfet/scripts/shifter.cir) · [接线表](../../../examples/shifter.json)

从 0.9 V 输入沿交叉耦合 PMOS 对追踪至 1.8 V 输出。在各自电源幅值的一半处读数，20 fF 负载的上升和下降延迟分别为 62.9 ps、196.5 ps。节点小波形与完整图采用同一次仿真的上升沿样本。

## 传输门与上升沿触发寄存器

[![传输门与上升沿触发寄存器](../../../examples/register.png)](../../../examples/register.pdf)

[可编辑 PPTX](../../../examples/register.pptx) · [PDF](../../../examples/register.pdf) · [PNG](../../../examples/register.png) · [生成代码](../../../skills/figfet/scripts/register.py)

左侧的两管展开图对应右侧四个星形传输门。小圆圈标出 PMOS 控制端，交换两条时钟线即可对调跟踪与保持相位。沿两条反馈支路可见，主锁存器进入保持状态时，从锁存器开始跟踪。四个上升沿依次采到 `1、0、0、1`，时钟理想互补，图中延时用于示意。

## 器件符号库

[![器件符号库](../../../examples/symbols.png)](../../../examples/symbols.pdf)

[可编辑 PPTX](../../../examples/symbols.pptx) · [PDF](../../../examples/symbols.pdf) · [PNG](../../../examples/symbols.png) · [生成代码](../../../skills/figfet/scripts/symbols.py)

复制原生器件组，或在代码中重用器件几何与端点。

## 标注线宽与可复制图元

[![标注线宽与可复制图元](../../../examples/notation.png)](../../../examples/notation.pdf)

[可编辑 PPTX](../../../examples/notation.pptx) · [PDF](../../../examples/notation.pdf) · [PNG](../../../examples/notation.png) · [生成代码](../../../skills/figfet/scripts/notation.py)

按 177.8 mm 印刷宽度标定。箭头、状态标记和区间色带可直接复制到同倍率图中。

[数据转换器](converters.md) · [模拟与射频电路](analog.md) · [电源管理](power.md) · [性能结果与统计](results.md) · [传感器与版图](physical.md) · **数字时序与器件符号**
