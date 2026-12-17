# 数据转换器

[首页](../../../README.zh-CN.md) · [全部分类](README.md) · [矢量图册](../../../gallery/IC-Paper-Figures.pdf) · [English](../../../gallery/converters.md)

**数据转换器** · [模拟与射频电路](analog.md) · [电源管理](power.md) · [性能结果与统计](results.md) · [传感器与版图](physical.md) · [数字时序与器件符号](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category converters
```

所有图都可在 PowerPoint 中分组编辑。示例采用解析模型或合成数据。

## 差分 SAR 的逐次逼近过程

[![差分 SAR 的逐次逼近过程](../../../examples/adc_system.png)](../../../examples/adc_system.pdf)

[可编辑 PPTX](../../../examples/adc_system.pptx) · [PDF](../../../examples/adc_system.pdf) · [PNG](../../../examples/adc_system.png) · [生成代码](../../../skills/ic-paper-figures/scripts/adc_system.py)

从两个 32C 电容阵列采到的 364 mV 差分输入，追到最终的 `101011`。比较器在上升沿采样，前五次判决在下降沿切换对应的电容对。右下局部图放大最后三次比较。

## 动态比较器与判决时序

[![动态比较器与判决时序](../../../examples/comparator.png)](../../../examples/comparator.pdf)

[可编辑 PPTX](../../../examples/comparator.pptx) · [PDF](../../../examples/comparator.pdf) · [PNG](../../../examples/comparator.png) · [生成代码](../../../skills/ic-paper-figures/scripts/comparator.py) · [引脚表](../../../examples/comparator.json)

沿较强放电支路找到先翻转的输出。右图给出判决先后关系，横轴无绝对时间刻度。

## 逐次逼近判决流程与逐位试探

[![逐次逼近判决流程与逐位试探](../../../examples/sar.png)](../../../examples/sar.pdf)

[可编辑 PPTX](../../../examples/sar.pptx) · [PDF](../../../examples/sar.pdf) · [PNG](../../../examples/sar.png) · [生成代码](../../../skills/ic-paper-figures/scripts/converters.py)

从保持电压出发，按比较器判决核对六位试探值和最终码字。

## 流水线架构与余量传递

[![流水线架构与余量传递](../../../examples/pipeline.png)](../../../examples/pipeline.pdf)

[可编辑 PPTX](../../../examples/pipeline.pptx) · [PDF](../../../examples/pipeline.pdf) · [PNG](../../../examples/pipeline.png) · [生成代码](../../../skills/ic-paper-figures/scripts/converters.py)

从级间边界读到单级的分段传递关系。

## 两相 MDAC 与参考选择

[![两相 MDAC 与参考选择](../../../examples/mdac.png)](../../../examples/mdac.pdf)

[可编辑 PPTX](../../../examples/mdac.pptx) · [PDF](../../../examples/mdac.pdf) · [PNG](../../../examples/mdac.png) · [生成代码](../../../skills/ic-paper-figures/scripts/mdac.py)

两相保持相同的器件坐标。沿两个比较器的输出核对参考选择和电荷守恒。

## 采样与建立时间

[![采样与建立时间](../../../examples/sampler.png)](../../../examples/sampler.pdf)

[可编辑 PPTX](../../../examples/sampler.pptx) · [PDF](../../../examples/sampler.pdf) · [PNG](../../../examples/sampler.png) · [生成代码](../../../skills/ic-paper-figures/scripts/draw_examples.py) · [引脚表](../../../examples/sampler.json)

用一阶解析响应核对达到 90% 所需的时间。

## 采样开关关断

[![采样开关关断](../../../examples/charge.png)](../../../examples/charge.pdf)

[可编辑 PPTX](../../../examples/charge.pptx) · [PDF](../../../examples/charge.pdf) · [PNG](../../../examples/charge.png) · [生成代码](../../../skills/ic-paper-figures/scripts/charge.py)

左图显示保持电压的总跳变，中图展示沟道电荷分配，右图只取节点浮置后的剩余栅压变化。三处电压跳变使用同一纵轴比例。

**数据转换器** · [模拟与射频电路](analog.md) · [电源管理](power.md) · [性能结果与统计](results.md) · [传感器与版图](physical.md) · [数字时序与器件符号](library.md)
