# FigFET 的工作流程

[简体中文首页](../../README.zh-CN.md) · [English](../../docs/workflow.md) · [安装与配置](setup.md) · [流程动图](../media/workflow.gif) · [动图源码](../../tools/demo.py)

![选图、器件符号和印刷样式共同决定构图，复核中发现的问题再反馈到绘图环节](../media/workflow.png)

智能体负责理解需求和决定画法，Python 模块负责按确定的几何参数绘图、检查电路连接和导出文件。动图展示各个绘图模块如何协同工作。

| 阶段 | 具体工作 | 相关指南与工具 |
|---|---|---|
| 理解需求 | 明确图要支撑的论点、依据和栏宽。判断读者需要看清的是电路拓扑、事件顺序，还是定量结果。 | [从绘图需求到论文插图](references/briefs.md) |
| 选择画法 | 确定图的类型、器件符号约定和印刷线宽。流程图里的三条路径共同决定同一幅图的构图。 | [示例选择](../../skills/ic-paper-figures/scripts/studio.py) · [器件符号](../../skills/ic-paper-figures/scripts/symbols.py) · [印刷样式](references/style.md) |
| 组织画面 | 将电路连线、器件、标签和实际波形编排成独立的 PowerPoint 形状组。用相同的输入设计不同构图。 | [寄存器绘图脚本](../../skills/ic-paper-figures/scripts/register.py) · [对照页脚本](../../skills/ic-paper-figures/scripts/options.py) |
| 检查与修订 | 有引脚清单时，对照端子坐标检查导线端点。检查对象类型与文字，渲染页面，再按实际尺寸和放大尺寸查看校样。回到源文件修正并复查。 | [检查布线](../../skills/ic-paper-figures/scripts/check_wiring.py) · [检查幻灯片](../../skills/ic-paper-figures/scripts/inspect_pptx.py) · [导出校样](../../skills/ic-paper-figures/scripts/render.py) |
| 导出 | 保存分组的 PPTX、矢量 PDF 和 PNG，保留绘图依据所对应的引脚清单或原始数据。 | [可编辑示例](../../examples/register.pptx) · [PDF](../../examples/register.pdf) · [PNG](../../examples/register.png) |

左侧三个模块共同决定一张图的画法。中央依次完成器件放置、布线和标注。检查发现问题时，橙色路径返回构图环节。复核通过后，绿色路径分流到三种文件。器件模块的图标取自[传输门示例](../../examples/register.pdf)。

## 修改自己的图

> 用 $ic-paper-figures 画出附件中的电路。希望读者能从最先发生的放电一路看到最终判决。保留我的晶体管名称，同一节点在电路图和时序图中用同一种颜色。按 177.8 mm 的栏宽给我三种构图。

收到对照页后，选定一版并说明要改的地方。例如，“保留 B 版。把时钟标签移开，别压住栅极引线，时间刻度保持不变。” 原来的候选方案会和修订稿分开保存。

如需通过命令行复现示例，可查阅[安装与配置](setup.md)和[多版构图对照](gallery/options.md)。

## 单独输出子图

按标题或字母选定一幅或多幅子图。`--columns both` 生成单栏和双栏两版，输出按实际印刷宽度设置。参见[独立子图与手工改稿](references/panels.md)。

```sh
python skills/ic-paper-figures/scripts/studio.py --only vco --panel list
python skills/ic-paper-figures/scripts/studio.py build/tank --only vco --panel a --columns both --render
```
