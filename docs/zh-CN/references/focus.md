[简体中文首页](../../../README.zh-CN.md) · [English](../../../skills/figfet/references/focus.md)

# 按需局部调整

默认使用[刊印尺寸](style.md)里的母版。作者点名后，只调整指定的器件、支路、子图或属性。先区分视觉放大与改变宽长比、并联倍数、器件参数或电路增益。保留已确认的原文件。只要求移动标注时，保留器件本身的位置、大小和端口。

## 在完整原理图中放大一只 MOS 管

> 把混频器的 M1 放大 15%，保持 M2、偏置电流、字号和线宽不变。

```sh
S=skills/figfet/scripts
python "$S/focus_device.py" examples/mixer.pptx --list
python "$S/emphasize_mos.py" examples/mixer.pptx build/mixer-emphasis --group M1 --scale 1.15 --render
```

命令另存完整可编辑的 `emphasis.pptx`，记录三端位置和远端连接到 `emphasis.json`，并输出 PDF 和 PNG。程序核对母版、器件比例、周围间距、导线远端以及未修改的图元。原稿继续使用标准尺寸检查。放大版本的尺寸属于局部例外，用随附的核对报告记录，不修改全局标准。

自动操作限于单独分组、竖直、标准三端的 FigFET MOS，每端有一根明确向外的直线引线。倍率大于 1 且不超过 1.35，实际取值还取决于周围空间。若名称重复，可选 `--list` 显示的唯一编号，如 `--group '#4'`。若空间不足、端口有歧义或可能碰线，先在源脚本重排受影响的局部，再复核连接。其他器件、成对调整、改标注或移支路也按这个原则处理。

## 单独导出局部大图

```sh
python "$S/focus_device.py" examples/mixer.pptx build/m1 --group M1 --scale 1.5 --render
python "$S/focus_device.py" research/figures/current_mode.pptx build/bridge \
  --group 'Bootstrap and synchronous bridge 1' --scale 1.5 --render
```

原稿保持不变。新目录中有可编辑的 `detail.pptx`、`detail.json`、PDF 和 PNG。倍率相对于原图实际刊印宽度。必要时用 `--width-mm` 指定宽度。器件、轮廓、箭头和文字一起等比放大，可重复使用 `--context` 保留相关分组。

只使用可信、单页、未旋转的原生图。程序保留能识别的 MOS、源或电容端口旁最长 8 pt 的原有直引线。核对截断位置、电源、控制端和回路，必要时加入上下文或重新标注端口。局部图不能独自证明完整电路的功能。

原位放大后，栅极到最近接点或端口须保留至少 6 pt 的可见引线。截取一对器件时，要带上连接两者的导线组。程序会检查可识别正交导线上的显式端点和接点。没有接点的交叉线保持独立。仅选择 MOS 并另加纯导线组时，程序会剔除与所选端子无关的孤立线和接点，原生编号记入 `omitted_context_wires_and_dots`。含多种器件的分组不自动清理。若会断开原有连接，程序会提示补充上下文。

```sh
python "$S/focus_device.py" examples/pair.pptx build/pair --group M1 --context M2 --context Conductors --scale 1.5 --render
```
