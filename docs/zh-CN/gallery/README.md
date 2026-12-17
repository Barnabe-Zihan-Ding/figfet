# FigFET 画廊

[首页](../../../README.zh-CN.md) · [42 张图册](../../../gallery/FigFET-gallery.pdf) · [多版构图对照](options.md) · [English](../../../gallery/README.md)

## 从正交失配到镜像抑制

同一个工作点贯穿四个面板。先沿 I、Q 两条通路找到增益与相位误差，再看这两个误差怎样留下镜像残量。下方把复频谱中的载波差与误差平面上的工作点对应起来。频谱采用合成数据。

[![低中频接收机的镜像抑制](../../../examples/quadrature.png)](../../../examples/quadrature.pdf)

[可编辑 PPTX](../../../examples/quadrature.pptx) · [矢量 PDF](../../../examples/quadrature.pdf) · [生成代码](../../../skills/figfet/scripts/quadrature.py) · [进入模拟与射频分类](analog.md)

## 六个分类

| [数据转换器](converters.md) | [模拟与射频电路](analog.md) |
|:---|:---|
| [![噪声整形 SAR](../../../docs/media/collections/converters.png)](converters.md) | [![交叉耦合 LC 振荡器](../../../docs/media/collections/analog.png)](analog.md) |
| **8 张** · 噪声整形、逐次逼近、流水线与采样 | **11 张** · 振荡器、混频器、推挽驱动、带隙基准与锁相环 |

| [电源管理](power.md) | [性能结果与统计](results.md) |
|:---|:---|
| [![交错式混合变换器](../../../docs/media/collections/power.png)](power.md) | [![112 Gb/s PAM4 眼图](../../../docs/media/collections/results.png)](results.md) |
| **7 张** · 交错并联、混合变换、死区与稳压器响应 | **8 张** · 四电平信号、频谱、建立、失配与功耗分布 |

| [传感器与版图](physical.md) | [数字时序与器件符号](library.md) |
|:---|:---|
| [![4T 像素与列采样](../../../docs/media/collections/physical.png)](physical.md) | [![6T SRAM 位单元与噪声容限](../../../docs/media/collections/library.png)](library.md) |
| **3 张** · 芯片堆叠、器件剖面与电容匹配 | **5 张** · SRAM、电平转换、寄存器、器件符号与标注 |

每张图提供分组 PPTX、矢量 PDF、PNG 及生成代码。数值来自解析模型、合成数据或教学电路的 ngspice 仿真。生成自己的图时可参阅[从需求选图](../references/briefs.md)与[复现指南](../setup.md)。
