# 传感器与版图

[首页](../../../README.zh-CN.md) · [全部分类](README.md) · [矢量图册](../../../gallery/IC-Paper-Figures.pdf) · [English](../../../gallery/physical.md)

[数据转换器](converters.md) · [模拟与射频电路](analog.md) · [电源管理](power.md) · [性能结果与统计](results.md) · **传感器与版图** · [数字时序与器件符号](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category physical
```

所有图都可在 PowerPoint 中分组编辑。示例采用解析模型或合成数据。

## 堆叠式 CMOS 图像传感器与相关双采样

[![堆叠式 CMOS 图像传感器与相关双采样](../../../examples/imager.png)](../../../examples/imager.pdf)

[可编辑 PPTX](../../../examples/imager.pptx) · [PDF](../../../examples/imager.pdf) · [PNG](../../../examples/imager.png) · [生成代码](../../../skills/ic-paper-figures/scripts/imager.py)

选中像素经源跟随器驱动列线。SEL 保持高电平，列电路先采复位电平，TX 导通完成电荷转移后再采信号电平。理想完全转移且源跟随器工作在线性区时，两次采样之差等于源跟随器增益乘以信号电荷量与浮动扩散节点电容之比。

## 光电二极管截面与跨阻读出

[![光电二极管截面与跨阻读出](../../../examples/section.png)](../../../examples/section.pdf)

[可编辑 PPTX](../../../examples/section.pptx) · [PDF](../../../examples/section.pdf) · [PNG](../../../examples/section.png) · [生成代码](../../../skills/ic-paper-figures/scripts/section_view.py)

区分载流子运动和常规电流方向，对照两端偏置、结电容与读出路径。

## 芯片规划与电容匹配

[![芯片规划与电容匹配](../../../examples/matching.png)](../../../examples/matching.pdf)

[可编辑 PPTX](../../../examples/matching.pptx) · [PDF](../../../examples/matching.pdf) · [PNG](../../../examples/matching.png) · [生成代码](../../../skills/ic-paper-figures/scripts/matching.py)

示意规划图按 10 µm 节距比较相邻阵列与共质心排布，不代表实际流片。

[数据转换器](converters.md) · [模拟与射频电路](analog.md) · [电源管理](power.md) · [性能结果与统计](results.md) · **传感器与版图** · [数字时序与器件符号](library.md)
