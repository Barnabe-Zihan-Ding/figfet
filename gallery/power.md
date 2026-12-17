# Power management · 电源管理

[Home](../README.md) · [中文首页](../README.zh-CN.md) · [PDF](IC-Paper-Figures.pdf)

[Data converters](converters.md) · [Analog circuits](analog.md) · **Power management** · [Performance and statistics](results.md) · [Device structure and layout](physical.md) · [Reusable symbols and annotations](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category power
```

Original illustrative circuits and synthetic or analytical data. All diagrams use editable PowerPoint objects.<br>
所有示例均为原创，使用解析模型或合成数据，预览来自同一份可编辑源文件。

## Two-output hybrid converter · 双输出混合变换器

![Two-output hybrid converter](../examples/hybrid.png)

[PowerPoint](../examples/hybrid.pptx) · [PDF](../examples/hybrid.pdf) · [PNG](../examples/hybrid.png) · [hybrid source](../skills/ic-paper-figures/scripts/power.py)

A 2:1 switched-capacitor divider feeds independently regulated buck cells.<br>
共享开关电容分压级，两路降压级各自闭环。

## Energy transfer and ripple · 能量传递与电感纹波

![Energy transfer and ripple](../examples/buck.png)

[PowerPoint](../examples/buck.pptx) · [PDF](../examples/buck.pdf) · [PNG](../examples/buck.png) · [buck source](../skills/ic-paper-figures/scripts/power.py)

Follow the colored current paths into the two slopes of one switching period.<br>
按相位追踪续流路径，并核对同色的电感电流斜率。

## Gate overlap and dead time · 交叠导通与死区

![Gate overlap and dead time](../examples/interlock.png)

[PowerPoint](../examples/interlock.pptx) · [PDF](../examples/interlock.pdf) · [PNG](../examples/interlock.png) · [interlock source](../skills/ic-paper-figures/scripts/interlock.py)

Compare ideal active-high commands for positive inductor current. The check means only that the commands do not overlap.<br>
假定电感电流为正，控制信号高电平有效。绿勾只表示两路指令无交叠。

## PMOS low-dropout regulator · PMOS 低压差稳压器

![PMOS low-dropout regulator](../examples/ldo.png)

[PowerPoint](../examples/ldo.pptx) · [PDF](../examples/ldo.pdf) · [PNG](../examples/ldo.png) · [ldo source](../skills/ic-paper-figures/scripts/power.py)

Verify feedback polarity and relate a load step to a normalized critically damped response.<br>
检查反馈极性，观察负载阶跃与临界阻尼归一化响应的对应关系。

## Load pulse at the regulator nodes · 负载脉冲与环路响应

![PMOS LDO with five local waveforms](../examples/ldo_nodes.png)

[PowerPoint](../examples/ldo_nodes.pptx) · [PDF](../examples/ldo_nodes.pdf) · [PNG](../examples/ldo_nodes.png) · [ldo_nodes source](../skills/ic-paper-figures/scripts/ldo_nodes.py) · [Pin map](../examples/ldo_nodes.json) · [Three layouts](options/README.md)

The orange load pulse lowers the sensed voltage. The error amplifier pulls the PMOS gate down and the pass current increases. Small traces show the direction of change on a common normalized time interval.<br>
橙色负载脉冲使采样电压下降，误差放大器拉低 PMOS 栅压，调整管电流增大。小波形共用归一化时间区间，纵轴分别缩放。

[Data converters](converters.md) · [Analog circuits](analog.md) · **Power management** · [Performance and statistics](results.md) · [Device structure and layout](physical.md) · [Reusable symbols and annotations](library.md)
