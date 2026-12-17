# FigFET 画廊

[首页](../../../README.zh-CN.md) · [34 张矢量图册](../../../gallery/IC-Paper-Figures.pdf) · [多版构图对照](options.md) · [English](../../../gallery/README.md)

## 从正交失配到镜像抑制

同一个工作点贯穿四个面板。先沿 I、Q 两条通路找到增益与相位误差，再看这两个误差怎样留下镜像残量。下方把复频谱中的载波差与误差平面上的工作点对应起来。频谱采用合成数据。

[![低中频接收机的镜像抑制](../../../examples/quadrature.png)](../../../examples/quadrature.pdf)

[可编辑 PPTX](../../../examples/quadrature.pptx) · [矢量 PDF](../../../examples/quadrature.pdf) · [生成代码](../../../skills/ic-paper-figures/scripts/quadrature.py) · [进入模拟与射频分类](analog.md)

## 六个分类

| [数据转换器](converters.md) | [模拟与射频电路](analog.md) |
|:---|:---|
| [![差分 SAR 的逐次逼近过程](../../../docs/media/collections/converters.png)](converters.md) | [![电荷泵锁相环与边沿对齐](../../../docs/media/collections/analog.png)](analog.md) |
| **7 张** · 逐次逼近、动态比较、流水线与电荷注入 | **7 张** · 锁相、正交失配、共模反馈、滤波与补偿 |

| [电源管理](power.md) | [性能结果与统计](results.md) |
|:---|:---|
| [![双相交错降压变换器的纹波抵消](../../../docs/media/collections/power.png)](power.md) | [![112 Gb/s PAM4 链路的采样裕量](../../../docs/media/collections/results.png)](results.md) |
| **6 张** · 交错并联、混合变换、死区与稳压器响应 | **8 张** · 四电平信号、频谱、建立、失配与功耗分布 |

| [传感器与版图](physical.md) | [数字时序与器件符号](library.md) |
|:---|:---|
| [![堆叠式 CMOS 图像传感器与相关双采样](../../../docs/media/collections/physical.png)](physical.md) | [![传输门与上升沿触发寄存器](../../../docs/media/collections/library.png)](library.md) |
| **3 张** · 芯片堆叠、器件剖面与电容匹配 | **3 张** · 寄存器、可复用器件符号与标注线宽 |

每张图提供分组 PPTX、矢量 PDF、PNG 及生成代码。数值来自解析模型或合成数据。生成自己的图时可参阅[从需求选图](../references/briefs.md)与[复现指南](../setup.md)。
