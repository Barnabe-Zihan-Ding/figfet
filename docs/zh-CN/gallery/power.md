# 电源管理

[首页](../../../README.zh-CN.md) · [全部分类](README.md) · [矢量图册](../../../gallery/IC-Paper-Figures.pdf) · [English](../../../gallery/power.md)

[数据转换器](converters.md) · [模拟与射频电路](analog.md) · **电源管理** · [性能结果与统计](results.md) · [传感器与版图](physical.md) · [数字时序与器件符号](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category power
```

所有图都可在 PowerPoint 中分组编辑。示例采用解析模型或合成数据。

## 开关电容分压与交错降压

[![开关电容分压与交错降压](../../../examples/multiphase.png)](../../../examples/multiphase.pdf)

[可编辑 PPTX](../../../examples/multiphase.pptx) · [PDF](../../../examples/multiphase.pdf) · [PNG](../../../examples/multiphase.png) · [生成代码](../../../skills/ic-paper-figures/scripts/multiphase.py)

理想 2:1 前级给两个降压桥臂供电，母线为 4 V。开关频率 2 MHz、占空比 3/8，每个 1 µH 支路的纹波峰峰值为 468.75 mA。两路相差半周期，共用输出端的合成电流纹波为 187.50 mA。

## 双相交错降压变换器的纹波抵消

[![双相交错降压变换器的纹波抵消](../../../examples/interleaved.png)](../../../examples/interleaved.pdf)

[可编辑 PPTX](../../../examples/interleaved.pptx) · [PDF](../../../examples/interleaved.pdf) · [PNG](../../../examples/interleaved.png) · [生成代码](../../../skills/ic-paper-figures/scripts/interleaved.py)

两相电流各自的颜色贯穿两个开关状态。在连续导通、两只无耦合电感相等、占空比 50%、相位差半个周期且忽略死区的理想条件下，两相纹波相互抵消。

## 双输出混合变换器

[![双输出混合变换器](../../../examples/hybrid.png)](../../../examples/hybrid.pdf)

[可编辑 PPTX](../../../examples/hybrid.pptx) · [PDF](../../../examples/hybrid.pdf) · [PNG](../../../examples/hybrid.png) · [生成代码](../../../skills/ic-paper-figures/scripts/power.py)

两个独立降压单元共用 2.4 V 母线。理想占空比 0.75 和 0.50 分别对应 1.8 V 和 1.2 V。沿每条反馈线找到各自的驱动器，两个负载合计消耗 960 mW。

## 能量传递与电感纹波

[![能量传递与电感纹波](../../../examples/buck.png)](../../../examples/buck.pdf)

[可编辑 PPTX](../../../examples/buck.pptx) · [PDF](../../../examples/buck.pdf) · [PNG](../../../examples/buck.png) · [生成代码](../../../skills/ic-paper-figures/scripts/power.py)

按相位追踪续流路径，并核对同色的电感电流斜率。

## 交叠导通与死区

[![交叠导通与死区](../../../examples/interlock.png)](../../../examples/interlock.pdf)

[可编辑 PPTX](../../../examples/interlock.pptx) · [PDF](../../../examples/interlock.pdf) · [PNG](../../../examples/interlock.png) · [生成代码](../../../skills/ic-paper-figures/scripts/interlock.py)

假定电感电流为正，控制信号高电平有效。绿勾只表示两路指令无交叠。

## PMOS 低压差稳压器

[![PMOS 低压差稳压器](../../../examples/ldo.png)](../../../examples/ldo.pdf)

[可编辑 PPTX](../../../examples/ldo.pptx) · [PDF](../../../examples/ldo.pdf) · [PNG](../../../examples/ldo.png) · [生成代码](../../../skills/ic-paper-figures/scripts/power.py)

检查反馈极性，观察负载阶跃与临界阻尼归一化响应的对应关系。

## 负载脉冲与环路响应

[![负载脉冲与环路响应](../../../examples/ldo_nodes.png)](../../../examples/ldo_nodes.pdf)

[可编辑 PPTX](../../../examples/ldo_nodes.pptx) · [PDF](../../../examples/ldo_nodes.pdf) · [PNG](../../../examples/ldo_nodes.png) · [生成代码](../../../skills/ic-paper-figures/scripts/ldo_nodes.py) · [引脚表](../../../examples/ldo_nodes.json) · [三版对照](options.md)

橙色负载脉冲使采样电压下降，误差放大器拉低 PMOS 栅压，调整管电流增大。小波形共用归一化时间区间，纵轴分别缩放。

[数据转换器](converters.md) · [模拟与射频电路](analog.md) · **电源管理** · [性能结果与统计](results.md) · [传感器与版图](physical.md) · [数字时序与器件符号](library.md)
