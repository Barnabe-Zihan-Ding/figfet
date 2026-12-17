<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/media/figfet-dark.svg">
    <img src="docs/media/figfet.svg" width="248" alt="FigFET">
  </picture>
</p>

<p align="center">
  <strong>面向模拟、混合信号与电源管理 IC 论文的绘图 Skill</strong><br>
  从电路与数据出发，生成可编辑的 PowerPoint、矢量 PDF 和 PNG 预览。
</p>

<p align="center">
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/actions/workflows/test.yml"><img src="https://github.com/Barnabe-Zihan-Ding/figfet/actions/workflows/test.yml/badge.svg?branch=main" alt="Figure tests"></a>
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest"><img src="https://img.shields.io/github/v/release/Barnabe-Zihan-Ding/figfet?label=release&amp;color=193fe8" alt="Latest release"></a>
  <a href="requirements.txt"><img src="https://img.shields.io/badge/Python-3.9%2B-285a94" alt="Python 3.9+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-167565" alt="MIT"></a>
</p>

<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="#安装">安装</a> &nbsp;·&nbsp;
  <a href="gallery/IC-Paper-Figures.pdf">27 张矢量图册</a> &nbsp;·&nbsp;
  <a href="gallery/options/README.md">多版对照</a> &nbsp;·&nbsp;
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest">下载</a>
</p>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/workflow.png">
  <img src="docs/media/workflow.gif" width="100%" alt="FigFET routes a design brief to figure selection, device symbols and print style. Native layers form a StrongARM comparator. Wiring and print checks feed revisions back into composition before export.">
</picture>

[静态流程图](docs/media/workflow.png) · [各模块如何配合](docs/workflow.md) · [动图源码](tools/demo.py)

## 打开一张图，试着改一个器件

> 把这张 StrongARM 比较器画成双栏图，保留管号。让人能从输入差分对的放电过程，一直读到输出判决。电路和时序里同一节点用同一种颜色。

[![StrongARM 比较器及复位、放电、再生过程](examples/comparator.png)](examples/comparator.pdf)

[可编辑 PPTX](examples/comparator.pptx) · [矢量 PDF](examples/comparator.pdf) · [引脚清单](examples/comparator.json) · [生成代码](skills/ic-paper-figures/scripts/comparator.py)

从蓝色支路可以一路追踪到先翻转的输出。打开 PowerPoint，选中一个晶体管组，修改下标或移动某一段波形，其余部分会保持原样。

## 安装

在项目目录下使用 [Skills CLI](https://github.com/vercel-labs/skills) 选择智能体。以下命令需要 Node.js 和 Python 3.9 或更高版本。

```sh
npx skills add Barnabe-Zihan-Ding/figfet --skill ic-paper-figures
python -m pip install python-pptx==1.0.2
```

将 Python 依赖装在智能体实际使用的环境中。导出 PDF 与 PNG 还需要 [LibreOffice 和 Poppler](docs/setup.md#rendering)。没有 Node.js 时，可以把[独立技能包](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/figfet-skill.zip)内的整个文件夹解压到客户端的技能目录。[安装和排错说明](docs/setup.md)

新开一个会话，附上网表、草图或数据。调用名保留为 `ic-paper-figures`，可以用中文提需求，所有图内文字都用英文。

> 用 $ic-paper-figures 画这张电路的两种开关状态。两幅图的器件位置对齐，标出每一相的电流路径，按 177.8 mm 双栏宽度给我三种构图。

开放式绘图默认比较三版。回复一个字母，智能体会继续改你选中的那版。例如[这三张 ADC 结果图](gallery/options/adc/compare.pdf)用同一组数据，分别突出综合性能、频谱和静态线性度。

## 分类画廊

每张图都附可编辑源文件、矢量 PDF、PNG 和生成代码。画廊使用原创电路插图、解析模型和合成数据。

| [数据转换](gallery/converters.md) | [模拟电路](gallery/analog.md) |
|:---|:---|
| [![两相 MDAC](examples/mdac.png)](gallery/converters.md) | [![全差分折叠共源共栅与共模反馈](examples/amplifier.png)](gallery/analog.md) |
| **6 张** · 比较器、SAR、流水线、MDAC 与采样误差 | **5 张** · OTA、补偿、反馈、滤波与斩波 |

| [电源管理](gallery/power.md) | [性能与统计](gallery/results.md) |
|:---|:---|
| [![混合变换器](examples/hybrid.png)](gallery/power.md) | [![建立时间与偏置电流](examples/design_map.png)](gallery/results.md) |
| **5 张** · 混合变换器、Buck、栅极时序和 LDO | **7 张** · ADC 测试、瞬态、失配、参数扫描与功耗 |

| [器件与版图](gallery/physical.md) | [可复用图元](gallery/library.md) |
|:---|:---|
| [![光电二极管及读出电路](examples/section.png)](gallery/physical.md) | [![器件符号](examples/symbols.png)](gallery/library.md) |
| **2 张** · 器件剖面、读出电路与匹配阵列 | **2 张** · 24 种符号示例、信号流、勾叉与时序色带 |

## 直接用 Python 出图

在仓库根目录下[配置环境](docs/setup.md)，再执行以下命令。只需 PowerPoint 时可以去掉 `--render`。

```sh
python skills/ic-paper-figures/scripts/studio.py --list
python skills/ic-paper-figures/scripts/studio.py build/adc --only performance --variants --render
```

打开 `build/adc/compare.pptx` 可以同时看三版，单图另存。ADC 性能图与 LDO 节点响应图有内置三版命令。其他题材由智能体根据电路构图，再用[对照页工具](skills/ic-paper-figures/references/briefs.md#compare-layouts)汇总。

## 投稿前核对

- **电路连接。** 六张示例附正交布线清单，可据此检查开路、短路和缺少的连接点。仍需结合真实电路核对[端口极性和工作状态](skills/ic-paper-figures/references/circuits.md)。
- **印刷尺寸。** 示例采用两倍编辑画布，[图册](gallery/IC-Paper-Figures.pdf)按 177.8 mm 排版。请在实际栏宽下检查[线宽、字号、颜色与留白](skills/ic-paper-figures/references/style.md)。
- **数据口径。** 定量结果要提供原始数据、单位和测试条件。示意波形只用于解释机制。[结果图说明](skills/ic-paper-figures/references/results.md)

[参与开发](CONTRIBUTING.md) · [选图盲测](evals/README.md) · [引用信息](CITATION.cff) · [MIT 许可](LICENSE)
