# 安装与配置 FigFET

[简体中文首页](../../README.zh-CN.md) · [English](../../docs/setup.md) · [工作流程](workflow.md)

## 在智能体中使用

[FigFET](../../skills/figfet/SKILL.md) 的安装名和目录名均为 `figfet`，调用时使用 `$figfet`。

如果已安装 Node.js，可在要使用 FigFET 的项目目录下运行 [Skills CLI](https://github.com/vercel-labs/skills) 安装命令，然后选择使用的智能体客户端。

```sh
npx skills add Barnabe-Zihan-Ding/figfet --skill figfet
```

手动安装时，下载并解压[发布版 ZIP](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/figfet-skill.zip)，把其中的 `figfet` 目录整体放到客户端的技能目录中。例如，Codex 的用户技能目录为 `$CODEX_HOME/skills` 或 `~/.codex/skills`。更新前先备份本地改动，安装完成后新开一个会话。若已克隆仓库，也可以直接使用 `skills/figfet`。

智能体需要 Python 3.9 或更高版本，以及 `python-pptx==1.0.2`。选好虚拟环境后，告诉智能体应使用哪个 Python 解释器。生成演示文稿的程序在本地运行，无需启动 PowerPoint 或提供 API 凭据。

## 从 v1 升级

FigFET 2 更改了技能标识。先备份本地改动，在原来使用的项目或用户范围内安装 `figfet`。把常用提示词中的调用名改为 `$figfet`，脚本路径改为 `skills/figfet/scripts/`。新开会话试画一张图，确认正常后把旧版移出技能目录，或使用原安装工具卸载旧版，只保留一份有效安装。需要按原路径复现旧项目时，可使用 [v1.2.0 发布包](https://github.com/Barnabe-Zihan-Ding/figfet/releases/tag/v1.2.0)。

## 复现一张示例图

安装 Git 和 Python 后，在终端执行以下命令。Windows 用户请在 PowerShell 中把创建和激活虚拟环境的两步分别换成 `py -m venv .venv` 和 `.venv\Scripts\Activate.ps1`。

```sh
git clone https://github.com/Barnabe-Zihan-Ding/figfet.git
cd figfet
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python skills/figfet/scripts/studio.py build --only comparator
python skills/figfet/scripts/check_wiring.py build/comparator.json
python skills/figfet/scripts/verify_drawing.py build/comparator.pptx --example comparator
python skills/figfet/scripts/inspect_pptx.py build/comparator.pptx --native --clean --width-mm 177.8
```

打开 `build/comparator.pptx` 即可编辑晶体管和时序波形。建议每次修订使用新的输出目录。手工编辑过的文件请另存，避免下次生成时被覆盖。

直接绘图无需安装仿真器。需要重新计算混频器、电平转换器和带隙基准的采样点时，请安装 ngspice，参阅[复现命令和成图回读](references/routing.md)。若手工改过 PowerPoint，应分别检查[版面差异](references/proofs.md)与实际连接。

## 导出 PDF 和 PNG

导出 PDF 和 PNG 需要 LibreOffice Impress 和 Poppler。macOS 用户可以用 Homebrew 安装。

```sh
brew install --cask libreoffice
brew install poppler
```

在 Ubuntu 上安装命令行工具和兼容的替代字体。

```sh
sudo apt-get update
sudo apt-get install python3-venv make libreoffice-impress poppler-utils fonts-liberation
```

其他系统请确保能从 PATH 找到 `soffice`、`pdftocairo`、`pdftotext`、`pdffonts` 和 `pdfimages`。配置完成后，在克隆的仓库根目录运行导出命令。

```sh
python skills/figfet/scripts/render.py --check --proof-px 880 build/comparator.pptx
```

导出后，`build` 目录下应有 `comparator.pdf`、`comparator.png` 和 `comparator.proof.png`。示例采用 Arial 粗体，编辑时的字号是印刷字号的两倍。将双栏 PDF 插入论文时，把宽度设为 177.8 mm。若栏宽更窄且内容密集，应重新排布。可以用[矢量图册](../../gallery/FigFET-gallery.pdf)核对实际印刷尺寸。

## 常见问题

| 遇到的问题 | 检查方法 |
|---|---|
| 客户端找不到 FigFET | 确认路径以 `figfet/SKILL.md` 结尾，再新开会话。使用 `$figfet` 调用。 |
| 无法导入 `pptx` 模块 | 用智能体实际使用的 Python 解释器运行 `python -m pip show python-pptx`。 |
| 导出 PDF 后下标偏小 | 先检查字体是否被替换，再查阅[下标渲染说明](references/templates.md#各项检查的适用范围)。字号补偿只作用于导出时的临时副本。 |
| 标签未通过检查 | 图内可见标签一律用英文，沿用作者的专业术语，保留希腊字母、符号和单位。 |
| 我的电路与示例不同 | 提供原理图或端子清单、工作状态和希望读者看懂的问题。智能体可以复用示例中的图元。 |
| 需要绘制实测结果 | 请提供原始数值、单位和测试条件。画廊中的数据仅用于示意。 |

只渲染来源可信的演示文稿。用本地办公软件处理第三方幻灯片前，先检查文件。

## 单独输出子图

按标题或字母选定一幅或多幅子图。`--columns both` 生成单栏和双栏两版，输出按实际印刷宽度设置。参见[独立子图与手工改稿](references/panels.md)。

```sh
python skills/figfet/scripts/studio.py --only vco --panel list
python skills/figfet/scripts/studio.py build/tank --only vco --panel a --columns both --render
```
