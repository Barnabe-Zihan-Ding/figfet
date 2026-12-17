# 从网表与仿真记录到论文插图

[简体中文首页](../../README.zh-CN.md) · [English](../../research/README.md)

## 只给网表

先识别器件、端口、共用网络、相位及层级。导入器支持结构化 SPICE 和一部分 Spectre 语法，不执行网表命令。已验证的五类布局包括五管 OTA、两级 Miller OTA、三或五级环振、带分压反馈的 LDO 和全差分采样保持级。其他结构可以通过显式布局映射绘制。未识别的工艺库单元应先核对端口。

[![两路镜像的采样保持级](../../research/figures/sha.png)](../../research/figures/sha.pdf)

[网表](../../research/circuits/sha.cir) · [原生 PPTX](../../research/figures/sha.pptx) · [LDO 图](../../research/figures/ldo.pdf) · [LDO 原稿](../../research/figures/ldo.pptx)

## 还没想好画什么

给出电路方向、CSV 或 TSV 文件和已知工况。技能会从 12 个方向的 36 个工程问题中选择主图和可选配图。七种计算流程覆盖瞬态、交流传递、相噪、相干频谱、扫描、统计与功率分析。单组数据可展示绝对表现，对照图需要核对其他工况是否相同。每次生成保留可编辑图、数据指纹、指标表和英文图注草稿。

[![同一放大器的两档负载对照](../../research/figures/load.png)](../../research/figures/load.pdf)

14 管折叠共源共栅 OTA 在负载从 2 pF 增加到 8 pF 后，单位增益频率从 19.22 MHz 降到 4.835 MHz。单看增益无法分辨输入接反。[对调输入后的相位对照](../../research/figures/polarity.pdf)能检出 180° 的变化。输出为开环传递特性，不能据此断言闭环稳定性。

## 复现实验

安装 [Python 环境和渲染工具](setup.md)，并将 ngspice 加入 PATH。在仓库根目录执行，输出目录请使用新名称。

```sh
S=skills/figfet/scripts
python "$S/netlist.py" research/circuits/sha.cir build/sha.json --draw build/sha.pptx
python "$S/render.py" --check build/sha.pptx
python "$S/publish.py" research/transfer/nominal.json build/load --compare research/transfer/loaded.json --factor load_f --keys "2 pF" "8 pF" --width transactions --render
python research/circuits/run.py build/data
python research/evaluate.py build/data build/trials --render
```

六类开发电路各选四个工况，共 24 份记录，已核对 120 项数值。另有 14 管 OTA 用于负载和极性检查。所有数据来自简化模型的晶体管级仿真。四种提示条件在同一道初步选图题上都答对了，尚未进行独立读者盲评。

## 改完图再换数据

先用 `plan.py` 选出只改变负载的两组。图面修订只支持本工具生成的单页图，保留横轴标题、变量名、指标和图例文字的小幅位移与部分文字颜色。对原图的修改保存在副本里，原目录不动。若人工改了数字或曲线，工具会报出冲突。

```sh
S=skills/figfet/scripts
T=research/transfer
python "$S/plan.py" "$T/nominal.json" "$T/loaded.json" "$T/reversed.json" --factor load_f
python "$S/publish.py" "$T/nominal.json" build/first --width transactions
cp build/first/figure.pptx build/annotated.pptx
python "$S/revise.py" build/first "$T/loaded.json" --edited build/annotated.pptx --out build/second --render
python "$S/revise.py" build/second "$T/loaded.json"
```

`circuit_review.py` 负责核对网表中的器件、端口、模型、名称与参数。依赖的结果由作者明确列出。`paper_values.py` 根据指定标记把已验证的指标填入另存的正文或表格草稿。它不会改动原文或自动识别未标记数字。

24 组工况替换均能更新数据并保留脚本模拟的 6 pt 横轴标题位移。24 次刻意改错指标均被拦下。该测试尚未覆盖真实作者在不同版本 Office 中的全部操作。
