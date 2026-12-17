<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/media/figfet-dark.svg">
    <img src="docs/media/figfet.svg" width="248" alt="FigFET">
  </picture>
</p>

<p align="center">
  <strong>面向 IEEE 风格集成电路论文的绘图技能</strong><br>
  从电路与数据出发，生成可编辑的 PowerPoint、矢量 PDF 和 PNG 预览。
</p>

<p align="center">
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/actions/workflows/test.yml"><img src="https://github.com/Barnabe-Zihan-Ding/figfet/actions/workflows/test.yml/badge.svg?branch=main" alt="绘图测试"></a>
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest"><img src="docs/media/release.svg" alt="最新版本"></a>
  <a href="requirements.txt"><img src="https://img.shields.io/badge/Python-3.9%2B-285a94" alt="Python 3.9+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-167565" alt="MIT"></a>
</p>

<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="#安装">安装</a> &nbsp;·&nbsp;
  <a href="docs/zh-CN/gallery/README.md">分类画廊</a> &nbsp;·&nbsp;
  <a href="gallery/FigFET-gallery.pdf">42 张图册</a> &nbsp;·&nbsp;
  <a href="docs/zh-CN/gallery/options.md">多版对照</a> &nbsp;·&nbsp;
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest">下载</a>
</p>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/workflow.png">
  <img src="docs/media/workflow.gif" width="100%" alt="从需求、选图、器件符号和印刷样式，到放置器件、布线、标注、检查、修订与导出。">
</picture>

[静态流程图](docs/media/workflow.png) · [各模块如何配合](docs/zh-CN/workflow.md) · [动图源码](tools/demo.py)

## 精选作品

[![堆叠式传感器、低中频接收机与 PAM4 链路](docs/media/selected.png)](gallery/FigFET-gallery.pdf)

[堆叠式传感器](examples/imager.pdf) · [镜像抑制](examples/quadrature.pdf) · [PAM4 采样裕量](examples/link.pdf) · [下载可编辑原图](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/FigFET-editable-examples.zip)

## 安装

在项目目录下使用 [Skills CLI](https://github.com/vercel-labs/skills) 选择智能体。以下命令需要 Node.js 和 Python 3.9 或更高版本。

```sh
npx skills add Barnabe-Zihan-Ding/figfet --skill figfet
python -m pip install python-pptx==1.0.2
```

将 Python 依赖装在智能体实际使用的环境中。导出 PDF 与 PNG 还需要 [LibreOffice 和 Poppler](docs/zh-CN/setup.md#导出-pdf-和-png)。没有 Node.js 时，可以把[独立技能包](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/figfet-skill.zip)内的整个文件夹解压到客户端的技能目录。[安装和排错说明](docs/zh-CN/setup.md)

新开一个会话，附上网表、草图或数据，用 `$figfet` 调用。可以用中文提需求，图内文字统一使用英文。[从 v1 升级](docs/zh-CN/setup.md#从-v1-升级)

## 从你的网表和仿真数据开始

### 系统实现图

> 用 $figfet 把双相同步降压转换器画成双栏主图。每一相的电流检测路径都要能追到 PWM 锁存器，还要看清两相如何共用电压反馈。

[![两路交错同步降压电路、自举驱动、蓝色电感直流电阻检测路径与共用电压环](research/figures/current_mode.png)](research/figures/current_mode.pdf)

[编辑电路图](research/figures/current_mode.pptx) · [矢量 PDF](research/figures/current_mode.pdf) · [沿回路读图](docs/zh-CN/research.md#双相降压转换器) · [绘图脚本](skills/figfet/scripts/current_mode.py)

### 仿真结果图

> 这几组 OTA 交流仿真用了不同的负载。画出增益和相位，再比较单位增益频率与输出主极点模型的估算结果。

[![折叠共源共栅 OTA 增益、相位与 17 点电容负载扫描](research/figures/folded_results.png)](research/figures/folded_results.pdf)

[编辑曲线图](research/figures/folded_results.pptx) · [OTA 电路图](research/figures/folded_circuit.pdf) · [小信号模型](research/figures/folded_model.pdf) · [SPICE 网表](research/transfer/folded.cir) · [复现步骤](docs/zh-CN/research.md#复现实验)

三张子图里的红、蓝标记分别对应 2 pF 和 8 pF 负载。负载增大后，仿真得到的单位增益频率从 **19.22 MHz 降至 4.835 MHz**。电路、小信号模型和曲线各有独立的可编辑原稿。

<details>
<summary><strong>时域示例</strong> · 全差分采样保持电路、建立过程与保持误差</summary>

> 标出采样边沿、进入 ±1 mV 误差带的建立时间，以及开关断开后的误差。

[![差分电压、建立时间与保持误差](research/figures/sha_results.png)](research/figures/sha_results.pdf)

[编辑曲线图](research/figures/sha_results.pptx) · [编辑电路图](research/figures/sha_circuit.pptx) · [SPICE 网表](research/circuits/sha.cir) · [重跑瞬态仿真](docs/zh-CN/research.md#复现实验)

</details>

[下载六张论文插图原稿](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/FigFET-Paper-Examples.zip) · [网表导入](docs/zh-CN/research.md#只给网表) · [按问题选图](docs/zh-CN/research.md#还没想好画什么) · [仿真与复现](docs/zh-CN/research.md) · [输入极性对照](research/figures/polarity.pdf)

## 重绘已有电路图

> 用 $figfet 把这张图重画成双栏电路图。保留器件编号，突出两条方向相反的路径，图注单独写。

按[电路重绘流程](docs/zh-CN/references/redraw.md)先记录可见端子，再重新安排版面。导出前检查路径与标注的颜色、字号、文字碰线和多余的标题或底栏。模糊的交叉点仍需结合原图或网表核实。

## 更新数据，保留标注

> 保留我调好的标注位置，把新一版负载扫描的单位增益频率同步到图和表里。

新版可以对比前后网表、筛选可配对的工况、重新计算并保留支持的局部修订。改过的数字或连线会要求复核。每次修订都另存到新目录。[修稿示例和验证范围](docs/zh-CN/research.md#改完图再换数据)

## 一个需求，三种构图

> 用 $figfet 把这组 ADC 数据画成双栏图。频谱里要能看清限制 SFDR 的杂散，同时保留动态性能、DNL 和 INL。先给我三个版本。

[![对照同一组数据，选择频谱优先的 B 版](docs/media/layouts.png)](docs/zh-CN/gallery/options.md)

三版使用同一组数据。这里选择 B 版，让频谱占满上排，三次谐波就有了单独标注的空间。

[编辑 B 版](gallery/options/adc/performance_B.pptx) · [查看矢量图](gallery/options/adc/performance_B.pdf) · [对比 ADC 和稳压器的三种构图](docs/zh-CN/gallery/options.md)

## 单独导出子图

> 把流水线 ADC 的 (a) 取出来，单栏和双栏各给一版，去掉 (a)，保留可编辑的器件与连线。

宽版保留横向信号流，窄版分两行排布八级电路。支持按字母多选，也能一次导出全部子图。

[子图用法](docs/zh-CN/references/panels.md) · [下载单栏和双栏子图](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/FigFET-panels.zip)

### 按需放大器件

> 把混频器里的 M1 放大 15%，其他器件和三端连接保持不变。

FigFET 另存修改后的完整图，逐一核对三根引线的远端。若空间不足，可以重排相邻支路，也可[单独导出可编辑的放大图](docs/zh-CN/references/focus.md)。原图保持不变。

## 分类画廊

[查看完整画廊](docs/zh-CN/gallery/README.md) · [低中频接收机的镜像抑制](examples/quadrature.pdf) · [按绘图需求选图](docs/zh-CN/references/briefs.md)

每张图提供可编辑的 PPTX、矢量 PDF、PNG 和生成代码。示例使用解析模型、合成数据或教学电路的 ngspice 仿真。

| [数据转换器](docs/zh-CN/gallery/converters.md) | [模拟与射频电路](docs/zh-CN/gallery/analog.md) |
|:---|:---|
| [![噪声整形 SAR](docs/media/collections/converters.png)](docs/zh-CN/gallery/converters.md) | [![交叉耦合 LC 振荡器](docs/media/collections/analog.png)](docs/zh-CN/gallery/analog.md) |
| **8 张** · 噪声整形、逐次逼近、流水线与采样 | **11 张** · 振荡器、混频器、推挽驱动、带隙基准与锁相环 |

| [电源管理](docs/zh-CN/gallery/power.md) | [性能结果与统计](docs/zh-CN/gallery/results.md) |
|:---|:---|
| [![交错式混合变换器](docs/media/collections/power.png)](docs/zh-CN/gallery/power.md) | [![112 Gb/s PAM4 眼图](docs/media/collections/results.png)](docs/zh-CN/gallery/results.md) |
| **7 张** · 交错并联、混合变换、死区与稳压器响应 | **8 张** · 四电平信号、频谱、建立、失配与功耗分布 |

| [传感器与版图](docs/zh-CN/gallery/physical.md) | [数字时序与器件符号](docs/zh-CN/gallery/library.md) |
|:---|:---|
| [![4T 像素与列采样](docs/media/collections/physical.png)](docs/zh-CN/gallery/physical.md) | [![6T SRAM 位单元与噪声容限](docs/media/collections/library.png)](docs/zh-CN/gallery/library.md) |
| **3 张** · 芯片堆叠、器件剖面与电容匹配 | **5 张** · SRAM、电平转换、寄存器、器件符号与标注 |

## 直接用 Python 出图

在仓库根目录下[配置环境](docs/zh-CN/setup.md)，再执行以下命令。只需 PowerPoint 时可以去掉 `--render`。

```sh
python skills/figfet/scripts/studio.py --list
python skills/figfet/scripts/studio.py build/adc --only performance --variants --render
python skills/figfet/scripts/studio.py build/panels --only pipeline --panel a --columns both --render
python skills/figfet/scripts/emphasize_mos.py examples/mixer.pptx build/mixer-emphasis --group M1 --scale 1.15 --render
python skills/figfet/scripts/focus_device.py examples/mixer.pptx build/m1 --group M1 --scale 1.5 --render
```

打开 `build/adc/compare.pptx` 可以同时看三版，单图另存。ADC 性能图与 LDO 节点响应图有内置三版命令。其他题材由智能体根据电路构图，再用[对照页工具](docs/zh-CN/references/briefs.md#比较多种构图)汇总。

## 从电路到仿真结果

[混频器](examples/mixer.pdf) · [带隙基准](examples/bandgap.pdf) · [电平转换器](examples/shifter.pdf)

三张图都附带[网表、仿真条件和复现方法](docs/zh-CN/references/routing.md)。改过 PowerPoint 后，检查器会回读导线、连接点和 MOS 端子，并把标签与定稿逐项比对。

## 投稿前核对

- **电路连接。** 检查器会核对标准 MOS 符号是否引出真实的栅极导线。九张示例支持从 [PPTX 回读接线](docs/zh-CN/references/routing.md)并与独立清单比对，可据此检查开路、短路和缺少的连接点。仍需结合真实电路核对[端口极性和工作状态](docs/zh-CN/references/circuits.md)。
- **版本差异。** [检查成图并对比两个 PDF](docs/zh-CN/references/proofs.md)。差异图会标出线条移位和颜色变化，24 组符号各有固定样张。
- **印刷尺寸。** 示例采用两倍编辑画布，[图册](gallery/FigFET-gallery.pdf)按 177.8 mm 排版。请在实际栏宽下检查[线宽、字号、颜色与留白](docs/zh-CN/references/style.md)。
- **数据口径。** 定量结果要提供原始数据、单位和测试条件。示意波形只用于解释机制。[结果图说明](docs/zh-CN/references/results.md)

[参与开发](docs/zh-CN/contributing.md) · [选图盲测](docs/zh-CN/evaluation.md) · [引用信息](CITATION.cff) · [MIT 许可](LICENSE)
