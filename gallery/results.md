# Performance and statistics · 性能结果与统计

[Home](../README.md) · [中文首页](../README.zh-CN.md) · [PDF](IC-Paper-Figures.pdf)

[Data converters](converters.md) · [Analog circuits](analog.md) · [Power management](power.md) · **Performance and statistics** · [Device structure and layout](physical.md) · [Reusable symbols and annotations](library.md)

```sh
python skills/ic-paper-figures/scripts/studio.py build --category results
```

Original illustrative circuits and synthetic or analytical data. All diagrams use editable PowerPoint objects.<br>
所有示例均为原创，使用解析模型或合成数据，预览来自同一份可编辑源文件。

## Static and dynamic ADC tests · ADC 静动态性能

![Static and dynamic ADC tests](../examples/performance.png)

[PowerPoint](../examples/performance.pptx) · [PDF](../examples/performance.pdf) · [PNG](../examples/performance.png) · [performance source](../skills/ic-paper-figures/scripts/performance.py)

One synthetic transfer curve determines the static errors and the quantization in all 15 coherent spectral tests.<br>
同一条合成转换特性决定静态误差和 15 个相干频点的量化结果。

## RC oscillator start-up and timing detail · RC 振荡器启动与稳态细节

![RC oscillator start-up and timing detail](../examples/scope.png)

[PowerPoint](../examples/scope.pptx) · [PDF](../examples/scope.pdf) · [PNG](../examples/scope.png) · [scope source](../skills/ic-paper-figures/scripts/scope_view.py)

Trace the same capacitor voltage, current and clock edges through both windows.<br>
沿同一条解析波形核对电容电压、电流和时钟边沿。

## LDO load application and release · LDO 加载与卸载

![LDO load application and release](../examples/settling.png)

[PowerPoint](../examples/settling.pptx) · [PDF](../examples/settling.pdf) · [PNG](../examples/settling.png) · [settling source](../skills/ic-paper-figures/scripts/settling.py)

Read the peak from the old operating point and recovery from ramp completion to final entry into the new band.<br>
峰值相对原工作点量取，恢复时间从斜坡结束算到最后一次进入新稳态误差带。

## Reference voltage across corners and mismatch · 基准源温漂与失配

![Reference voltage across corners and mismatch](../examples/variation.png)

[PowerPoint](../examples/variation.pptx) · [PDF](../examples/variation.pdf) · [PNG](../examples/variation.png) · [variation source](../skills/ic-paper-figures/scripts/variation.py)

Compare box temperature coefficients. The histogram retains all 1,000 synthetic samples including both tails.<br>
比较区间温度系数，直方图保留全部 1,000 个合成样本及上下两端的越界点。

## Settling surface and bias selection · OTA 建立时间曲面与偏置选择

![Settling surface and bias selection](../examples/design_map.png)

[PowerPoint](../examples/design_map.pptx) · [PDF](../examples/design_map.pdf) · [PNG](../examples/design_map.png) · [design_map source](../skills/ic-paper-figures/scripts/design_map.py)

Read the 60 ns limit from three load slices through the same surface.<br>
用同一曲面的三条负载截线求满足 60 ns 要求的最小偏置。

## Efficiency gain and loss components · 效率差值与损耗分解

![Efficiency gain and loss components](../examples/losses.png)

[PowerPoint](../examples/losses.pptx) · [PDF](../examples/losses.pdf) · [PNG](../examples/losses.png) · [losses source](../skills/ic-paper-figures/scripts/results.py) · [Data](../examples/losses.csv)

The same load links the absolute efficiencies, their difference in percentage points and the component totals in mW.<br>
同一负载点贯穿绝对效率、以百分点计的差值及毫瓦级分项损耗。

## SAR ADC power and active area · SAR ADC 功耗与有源面积

![SAR ADC power and active area](../examples/budget.png)

[PowerPoint](../examples/budget.pptx) · [PDF](../examples/budget.pdf) · [PNG](../examples/budget.png) · [budget source](../skills/ic-paper-figures/scripts/budget.py) · [Data](../examples/budget.csv)

Both pies use one module order and color mapping. Each denominator is independent. Percentages round individually.<br>
两张饼图保持模块顺序和颜色，分别以总功耗和有源面积为分母，百分比单独四舍五入。

[Data converters](converters.md) · [Analog circuits](analog.md) · [Power management](power.md) · **Performance and statistics** · [Device structure and layout](physical.md) · [Reusable symbols and annotations](library.md)
