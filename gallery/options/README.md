# Compare layouts · 方案对照

[Home](../../README.md) · [中文首页](../../README.zh-CN.md) · [Build instructions](../../skills/ic-paper-figures/references/briefs.md#compare-layouts)

Each option has a clean slide at the same print width. The review sheet groups the complete drawings under A, B and C. All curves are illustrative.<br>
单图保持同一印刷宽度。字母与方案标题只出现在对照页，图内全部使用英文。波形与数据用于说明画法。

## LDO

![Load pulse with three placements of the same five waveforms](ldo/compare.proof.png)

[Editable review](ldo/compare.pptx) · [Vector review](ldo/compare.pdf) · [Source](../../skills/ic-paper-figures/scripts/ldo_nodes.py)

| Layout | Best for | Clean figure |
|---|---|---|
| **A** · Local responses | Trace the feedback path directly on the circuit · 就地读懂环路 | [PPTX](ldo/ldo_nodes_A.pptx) · [PDF](ldo/ldo_nodes_A.pdf) |
| **B** · Shared time axis | Compare the two edges · 共用时间轴核对两个跳变 | [PPTX](ldo/ldo_nodes_B.pptx) · [PDF](ldo/ldo_nodes_B.pdf) |
| **C** · Signal sequence | Follow each quantity in order · 从负载讲到调整管电流 | [PPTX](ldo/ldo_nodes_C.pptx) · [PDF](ldo/ldo_nodes_C.pdf) |

## ADC

![Three compositions of the same ADC data](adc/compare.proof.png)

[Editable review](adc/compare.pptx) · [Vector review](adc/compare.pdf) · [Source](../../skills/ic-paper-figures/scripts/adc_options.py)

| Layout | Best for | Clean figure |
|---|---|---|
| **A** · Balanced panels | Overview of static and dynamic performance · 综合性能 | [PPTX](adc/performance_A.pptx) · [PDF](adc/performance_A.pdf) |
| **B** · Spectrum first | Locate the spur that limits SFDR · 突出限制 SFDR 的杂散 | [PPTX](adc/performance_B.pptx) · [PDF](adc/performance_B.pdf) |
| **C** · Linearity first | Read the error across codes · 突出逐码线性误差 | [PPTX](adc/performance_C.pptx) · [PDF](adc/performance_C.pdf) |
