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
  <a href="gallery/IC-Paper-Figures.pdf">34 张矢量图册</a> &nbsp;·&nbsp;
  <a href="docs/zh-CN/gallery/options.md">多版对照</a> &nbsp;·&nbsp;
  <a href="https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest">下载</a>
</p>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/workflow.png">
  <img src="docs/media/workflow.gif" width="100%" alt="从需求、选图、器件符号和印刷样式，到放置器件、布线、标注、检查、修订与导出。">
</picture>

[静态流程图](docs/media/workflow.png) · [各模块如何配合](docs/zh-CN/workflow.md) · [动图源码](tools/demo.py)

## 从像素阵列到两次采样

> 画一张双栏图。左边展开堆叠式传感器，右边从一个 4T 像素追到列采样电容。让读者一眼看出，复位和信号各在哪个时刻采样。

[![堆叠式传感器、四管像素与相关双采样时序](examples/imager.png)](examples/imager.pdf)

[可编辑 PPTX](examples/imager.pptx) · [矢量 PDF](examples/imager.pdf) · [生成代码](skills/ic-paper-figures/scripts/imager.py) · [浏览传感器与版图](docs/zh-CN/gallery/physical.md)

橙色和蓝色分别标出复位与信号采样。两条支路、对应的采样窗口和列电压上的采样点一一对应。芯片分层、像素电路和时序均由原生 PowerPoint 对象组成，能单独调整。

## 安装

在项目目录下使用 [Skills CLI](https://github.com/vercel-labs/skills) 选择智能体。以下命令需要 Node.js 和 Python 3.9 或更高版本。

```sh
npx skills add Barnabe-Zihan-Ding/figfet --skill ic-paper-figures
python -m pip install python-pptx==1.0.2
```

将 Python 依赖装在智能体实际使用的环境中。导出 PDF 与 PNG 还需要 [LibreOffice 和 Poppler](docs/zh-CN/setup.md#导出-pdf-和-png)。没有 Node.js 时，可以把[独立技能包](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/figfet-skill.zip)内的整个文件夹解压到客户端的技能目录。[安装和排错说明](docs/zh-CN/setup.md)

新开一个会话，附上网表、草图或数据。调用名保留为 `ic-paper-figures`，可以用中文提需求，所有图内文字都用英文。

> 用 $ic-paper-figures 画这张电路的两种开关状态。两幅图的器件位置对齐，标出每一相的电流路径，按 177.8 mm 双栏宽度给我三种构图。

开放式绘图默认比较三版。回复一个字母，智能体会继续改你选中的那版。例如[这三张 ADC 结果图](gallery/options/adc/compare.pdf)用同一组数据，分别突出综合性能、频谱和静态线性度。

## 分类画廊

[查看完整画廊](docs/zh-CN/gallery/README.md) · [低中频接收机的镜像抑制](examples/quadrature.pdf) · [按绘图需求选图](docs/zh-CN/references/briefs.md)

每张图提供可编辑的 PPTX、矢量 PDF、PNG 和生成代码。示例使用解析模型或合成数据。

| [数据转换器](docs/zh-CN/gallery/converters.md) | [模拟与射频电路](docs/zh-CN/gallery/analog.md) |
|:---|:---|
| [![差分 SAR 的逐次逼近过程](docs/media/collections/converters.png)](docs/zh-CN/gallery/converters.md) | [![电荷泵锁相环与边沿对齐](docs/media/collections/analog.png)](docs/zh-CN/gallery/analog.md) |
| **7 张** · 逐次逼近、动态比较、流水线与电荷注入 | **7 张** · 锁相、正交失配、共模反馈、滤波与补偿 |

| [电源管理](docs/zh-CN/gallery/power.md) | [性能结果与统计](docs/zh-CN/gallery/results.md) |
|:---|:---|
| [![双相交错降压变换器的纹波抵消](docs/media/collections/power.png)](docs/zh-CN/gallery/power.md) | [![112 Gb/s PAM4 链路的采样裕量](docs/media/collections/results.png)](docs/zh-CN/gallery/results.md) |
| **6 张** · 交错并联、混合变换、死区与稳压器响应 | **8 张** · 四电平信号、频谱、建立、失配与功耗分布 |

| [传感器与版图](docs/zh-CN/gallery/physical.md) | [数字时序与器件符号](docs/zh-CN/gallery/library.md) |
|:---|:---|
| [![堆叠式 CMOS 图像传感器与相关双采样](docs/media/collections/physical.png)](docs/zh-CN/gallery/physical.md) | [![传输门与上升沿触发寄存器](docs/media/collections/library.png)](docs/zh-CN/gallery/library.md) |
| **3 张** · 芯片堆叠、器件剖面与电容匹配 | **3 张** · 寄存器、可复用器件符号与标注线宽 |

## 直接用 Python 出图

在仓库根目录下[配置环境](docs/zh-CN/setup.md)，再执行以下命令。只需 PowerPoint 时可以去掉 `--render`。

```sh
python skills/ic-paper-figures/scripts/studio.py --list
python skills/ic-paper-figures/scripts/studio.py build/adc --only performance --variants --render
```

打开 `build/adc/compare.pptx` 可以同时看三版，单图另存。ADC 性能图与 LDO 节点响应图有内置三版命令。其他题材由智能体根据电路构图，再用[对照页工具](docs/zh-CN/references/briefs.md#比较多种构图)汇总。

## 投稿前核对

- **电路连接。** 检查器会核对标准 MOS 符号是否引出真实的栅极导线。六张示例附正交布线清单，可据此检查开路、短路和缺少的连接点。仍需结合真实电路核对[端口极性和工作状态](docs/zh-CN/references/circuits.md)。
- **印刷尺寸。** 示例采用两倍编辑画布，[图册](gallery/IC-Paper-Figures.pdf)按 177.8 mm 排版。请在实际栏宽下检查[线宽、字号、颜色与留白](docs/zh-CN/references/style.md)。
- **数据口径。** 定量结果要提供原始数据、单位和测试条件。示意波形只用于解释机制。[结果图说明](docs/zh-CN/references/results.md)

[参与开发](docs/zh-CN/contributing.md) · [选图盲测](docs/zh-CN/evaluation.md) · [引用信息](CITATION.cff) · [MIT 许可](LICENSE)
