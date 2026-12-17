# 性能结果与统计

[首页](../../../README.zh-CN.md) · [全部分类](README.md) · [矢量图册](../../../gallery/IC-Paper-Figures.pdf) · [English](../../../gallery/results.md)

[数据转换器](converters.md) · [模拟与射频电路](analog.md) · [电源管理](power.md) · **性能结果与统计** · [传感器与版图](physical.md) · [数字时序与器件符号](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category results
```

所有图都可在 PowerPoint 中分组编辑。示例采用解析模型或合成数据。

## 112 Gb/s PAM4 链路的采样裕量

[![112 Gb/s PAM4 链路的采样裕量](../../../examples/link.png)](../../../examples/link.pdf)

[可编辑 PPTX](../../../examples/link.pptx) · [PDF](../../../examples/link.pdf) · [PNG](../../../examples/link.png) · [生成代码](../../../skills/ic-paper-figures/scripts/link.py)

眼图与 32,768 点采样直方图共用电压刻度。低误码率来自对电压噪声和时钟抖动分布的积分，独立于图中有限条眼图轨迹。在误码率 10⁻⁶、均方根抖动 24 mUI 时，水平开口为 0.581 UI，按 56 GBd 折算为 10.37 ps。

## ADC 静动态性能

[![ADC 静动态性能](../../../examples/performance.png)](../../../examples/performance.pdf)

[可编辑 PPTX](../../../examples/performance.pptx) · [PDF](../../../examples/performance.pdf) · [PNG](../../../examples/performance.png) · [生成代码](../../../skills/ic-paper-figures/scripts/performance.py)

同一条合成转换特性决定静态误差和 15 个相干频点的量化结果。

## RC 振荡器启动与稳态细节

[![RC 振荡器启动与稳态细节](../../../examples/scope.png)](../../../examples/scope.pdf)

[可编辑 PPTX](../../../examples/scope.pptx) · [PDF](../../../examples/scope.pdf) · [PNG](../../../examples/scope.png) · [生成代码](../../../skills/ic-paper-figures/scripts/scope_view.py)

沿同一条解析波形核对电容电压、电流和时钟边沿。

## LDO 加载与卸载

[![LDO 加载与卸载](../../../examples/settling.png)](../../../examples/settling.pdf)

[可编辑 PPTX](../../../examples/settling.pptx) · [PDF](../../../examples/settling.pdf) · [PNG](../../../examples/settling.png) · [生成代码](../../../skills/ic-paper-figures/scripts/settling.py)

峰值相对原工作点量取，恢复时间从斜坡结束算到最后一次进入新稳态误差带。

## 基准源温漂与失配

[![基准源温漂与失配](../../../examples/variation.png)](../../../examples/variation.pdf)

[可编辑 PPTX](../../../examples/variation.pptx) · [PDF](../../../examples/variation.pdf) · [PNG](../../../examples/variation.png) · [生成代码](../../../skills/ic-paper-figures/scripts/variation.py)

比较区间温度系数，直方图保留全部 1,000 个合成样本及上下两端的越界点。

## OTA 建立时间曲面与偏置选择

[![OTA 建立时间曲面与偏置选择](../../../examples/design_map.png)](../../../examples/design_map.pdf)

[可编辑 PPTX](../../../examples/design_map.pptx) · [PDF](../../../examples/design_map.pdf) · [PNG](../../../examples/design_map.png) · [生成代码](../../../skills/ic-paper-figures/scripts/design_map.py)

用同一曲面的三条负载截线求满足 60 ns 要求的最小偏置。

## 效率差值与损耗分解

[![效率差值与损耗分解](../../../examples/losses.png)](../../../examples/losses.pdf)

[可编辑 PPTX](../../../examples/losses.pptx) · [PDF](../../../examples/losses.pdf) · [PNG](../../../examples/losses.png) · [生成代码](../../../skills/ic-paper-figures/scripts/results.py) · [数据](../../../examples/losses.csv)

同一负载点贯穿绝对效率、以百分点计的差值及毫瓦级分项损耗。

## SAR ADC 功耗与有源面积

[![SAR ADC 功耗与有源面积](../../../examples/budget.png)](../../../examples/budget.pdf)

[可编辑 PPTX](../../../examples/budget.pptx) · [PDF](../../../examples/budget.pdf) · [PNG](../../../examples/budget.png) · [生成代码](../../../skills/ic-paper-figures/scripts/budget.py) · [数据](../../../examples/budget.csv)

两张环图按相同顺序排列各模块。实心点表示功耗占比，空心点表示面积占比，横向距离对应两者的百分点差。总功耗为 820 µW，有源面积为 0.084 mm²。

[数据转换器](converters.md) · [模拟与射频电路](analog.md) · [电源管理](power.md) · **性能结果与统计** · [传感器与版图](physical.md) · [数字时序与器件符号](library.md)
