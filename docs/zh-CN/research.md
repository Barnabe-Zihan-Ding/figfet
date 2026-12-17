# 从网表与仿真记录到论文插图

[简体中文首页](../../README.zh-CN.md) · [English](../../research/README.md)

## 双相降压转换器

[![峰值电流模式降压系统与两相电流检测回路](../../research/figures/current_mode.png)](../../research/figures/current_mode.pdf)

[可编辑 PPTX](../../research/figures/current_mode.pptx) · [双栏 PDF](../../research/figures/current_mode.pdf) · [生成脚本](../../skills/figfet/scripts/current_mode.py)

每相时钟置位锁存器并复位补偿斜坡。非交叠逻辑控制上下管，驱动器包含电平移位，高侧由自举电容供电。沿蓝色回路看，在检测放大器输入电流可忽略且 $R_S C_S = L/r_L$ 时，检测电容两端电压跟随绕组电阻压降 $r_L i_L$。检测信号放大后与斜坡相加，超过共用控制电压时复位本相锁存器。输出电压上升时，右侧跨导放大器下调峰值指令。

这张图是原创控制原理示例，小波形只表示相对时序。运行 `python skills/figfet/scripts/current_mode.py build/buck --render` 可生成 177.8 mm 宽的双栏图。下面的 OTA 与采样保持仿真是另外两组示例。

## 只给网表

先识别器件、端口、共用网络、相位及层级。导入器支持结构化 SPICE 和一部分 Spectre 语法，不执行网表命令。已验证的五类布局包括五管 OTA、两级 Miller OTA、三或五级环振、带分压反馈的 LDO 和全差分采样保持级。其他结构可以通过显式布局映射绘制。未识别的工艺库单元应先核对端口。

[![两路镜像的采样保持级](../../research/figures/sha_circuit.png)](../../research/figures/sha_circuit.pdf)

[网表](../../research/circuits/sha.cir) · [原生 PPTX](../../research/figures/sha_circuit.pptx) · [LDO 图](../../research/figures/ldo.pdf) · [LDO 原稿](../../research/figures/ldo.pptx)

## 采样保持电路与瞬态结果

[![差分瞬态波形、建立时间与保持误差](../../research/figures/sha_results.png)](../../research/figures/sha_results.pdf)

[编辑性能图](../../research/figures/sha_results.pptx) · [矢量 PDF](../../research/figures/sha_results.pdf) · [可选的组合预览](../../research/figures/sha_plate.pdf) · [绘图脚本](../../research/sha_plate.py)

负载为 3 pF 时，输入在 20 ns 开始跳变。输出在 80 ns 进入 ±1 mV 误差带，此后直到 395 ns 都在带内，由此读得建立时间 60.0 ns。开关从 400 ns 开始断开，450 ns 处的差分输出比 0.3 V 目标值高 1.257 mV。

## 还没想好画什么

给出电路方向、CSV 或 TSV 文件和已知工况。技能会从 12 个方向的 36 个工程问题中选择主图和可选配图。七种计算流程覆盖瞬态、交流传递、相噪、相干频谱、扫描、统计与功率分析。单组数据可展示绝对表现，对照图需要核对其他工况是否相同。每次生成保留可编辑图、数据指纹、指标表和英文图注草稿。

[![放大器的交流响应与负载扫描](../../research/figures/folded_results.png)](../../research/figures/folded_results.pdf)

[编辑电路图](../../research/figures/folded_circuit.pptx) · [编辑小信号模型](../../research/figures/folded_model.pptx) · [编辑性能图](../../research/figures/folded_results.pptx) · [组合预览](../../research/figures/folded.pdf) · [绘图脚本](../../research/transfer/showcase.py) · [17 点负载扫描](../../research/transfer/sweep.csv)

默认导出三张独立插图，加上 `--overview` 才会额外生成组合预览。电路图中橙色箭头表示支路电流方向，两条小正弦波表示差分激励的相位关系。电路图采用针对这份网表设计的布局，脚本根据实际网表核对端子。小信号模型以正输入减负输入为控制电压，向下的受控源标为负值，正差分输入使输出上升。负载扫描中的实线是一阶估算，圆点是 ngspice 仿真。

14 管折叠共源共栅 OTA 在负载从 2 pF 增加到 8 pF 后，单位增益频率从 19.22 MHz 降到 4.835 MHz。单看增益无法分辨输入接反。[对调输入后的相位对照](../../research/figures/polarity.pdf)能检出 180° 的变化。输出为开环传递特性，不能据此断言闭环稳定性。

## 复现实验

安装 [Python 环境和渲染工具](setup.md)，并将 ngspice 加入 PATH。在仓库根目录执行，输出目录请使用新名称。

```sh
S=skills/figfet/scripts
python "$S/netlist.py" research/circuits/sha.cir build/sha.json --draw build/sha.pptx
python "$S/render.py" --check build/sha.pptx
python "$S/publish.py" research/transfer/nominal.json build/load --compare research/transfer/loaded.json --factor load_f --keys "2 pF" "8 pF" --width transactions --render
python research/circuits/run.py build/data
python research/sha_plate.py build/data build/sha-plate --render
python research/transfer/replay.py build/ac
python research/transfer/showcase.py build/ota-plate --records build/ac --sweep --render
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

## 用解析模型核对积分频带

```sh
python research/jitter.py build/jitter --width double --render
```

[振荡器示例](../../research/jitter.py)生成 1 kHz 至 100 MHz 的合成单边带相位噪声谱，只积分 100 kHz 至 10 MHz。程序分别核对抖动有效值、1 MHz 两侧的方差占比，再回读可编辑图、指标和图注。这项数值校验单独列出，不计入晶体管级仿真实验。

处理自己的记录时，先分离离散杂散，再将 `spur_policy` 设为 `continuous_only`。用 `start` 和 `stop` 指定频偏上下限，单位为 Hz。可用 `"band_edges_hz": "decades"` 按十倍频划分，也可给出含两端的递增频率列表。缺少载频时只报告方差占比。各段抖动有效值要按平方和开方合并。修改积分区间、分段、载频或杂散处理方式时，重新生成图和图注。
