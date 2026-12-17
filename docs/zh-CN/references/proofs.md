# 成图复核

保留定稿的 PPTX、PDF 和独立端口或数据表。在仓库根目录运行下列命令。单独安装时，把 `S` 改成技能目录下 `scripts` 的绝对路径。

```sh
S=skills/figfet/scripts
python "$S/print_audit.py" build/ota.pptx --width-mm 177.8 --pdf build/ota.pdf
python "$S/compare_proofs.py" examples/ota.pdf build/ota.pdf build/change.png
```

## 按实际栏宽检查

请按论文放置宽度读回保存后的 PPTX。按符号母版检查电流源外形与箭头、受控源菱形、放大器比例与正负端、栅驱动、二极管阴极、电容极板位置等。沿用器件库原有对象名。另起名称的自由形状、外来图片和特殊符号仍须人工对照，电气极性需回到电路核实。

未指定栏宽时，1008 pt 编辑页按 504 pt 检查，其他页按原尺寸。检查器解析单页原生 FigFET 图形的分组平移与缩放。分组旋转或镜像应先在生成器中展开。另用 `inspect_pptx.py --native --clean` 核对原生内容和备注。

- 先处理明确错误，包括基础字号小于 6.5 pt、图内中文、具名器件线宽、MOS 结构和栅极引线、实心连接点、电源横线两侧外伸不足 1.5 pt。
- 传入同一次导出的 PDF 后，程序按 Poppler 词框内部检查文字之间、文字与指定直线之间的碰撞。标注位置以左上角为原点，单位为印刷点。词框不完全等于墨迹，网格线、遮罩、旋转文字和刻意叠加需放大 3–4 倍复核。曲线、自定义符号和未命名线条仍需人工检查。加 `--strict` 可将提示也视为失败。
- 灰度下沿支路检查符号、波形、图注和正负号。几何检查无法判定反馈极性或稳定性。

对于单独导出的子图，运行 `print_audit.py` 时也加上 `--panel`。此模式按具名器件长度或线宽的中位数估算缩放，采用拆图时相同的线宽限制，检查相对比例。基础字号仍按实际栏宽核对。所有器件同时等比缩放无法从相对比例识别，绝对尺寸应在原始整图上检查。

## 对比两个版本

两个 PDF 的页面大小、原点和旋转角须一致。默认按 144 dpi 在原位渲染，二倍编辑页缩至实际尺寸相当于 288 dpi。逐通道容差为 8/255。仅在字体和渲染环境完全相同时用 `--strict --tolerance 0`。

蓝色为删去的墨迹，红色为新增，橙色为改色等其他差异，共同墨迹为灰色。程序返回变化像素数、外框和墨迹交并比。只改颜色时交并比也可能为 1。须检查差异图，不移动图层来掩盖偏移。

## 复现标准样张

```sh
python "$S/studio.py" build --only symbols
python "$S/print_audit.py" build/symbols.pptx --plate symbols
python "$S/render.py" --check --proof-px 880 build/symbols.pptx
python "$S/compare_proofs.py" examples/symbols.pdf build/symbols.pdf build/diff.png --plate symbols
```

将 `symbols` 替换成 `notation` 可检查标注层级。`print_profile.json` 锁定 FigFET 的 24 组器件、两组标注和源文件指纹。母版来自 v2.0.0，独立电流源在 v2.4.4 按刊印尺寸重新校准。作者明确要求放大器件时，保留母版并另存[局部核对报告](focus.md)。重绘不会自动覆盖标准样张。更新标准时须独立审阅图稿和指纹。

[Yu 等人的论文](https://doi.org/10.1109/JSSC.2026.3749176)中图 2–4 的导线与器件线宽约为 0.658/1.187、0.814/1.468、0.817/1.473 pt，FigFET 使用 0.75/1.35 pt。详见[印刷规范](style.md)。分开检验几何、像素与连接的思路参考了 Analog Canvas 的[视觉规范](https://github.com/cascode-ai/analog-canvas/blob/main/docs/specs/razavi-visual-contract.md#pixel-fidelity)与[测试矩阵](https://github.com/cascode-ai/analog-canvas/blob/main/docs/testing/contract-matrix.md)。这里的代码和样张均为 FigFET 独立实现。
