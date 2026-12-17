[简体中文首页](../../../README.zh-CN.md) · [English](../../../skills/figfet/references/templates.md)

# 生成、改绘与检查

安装列出的依赖后，技能包可独立运行。以下命令以技能目录为工作目录。也可以使用脚本的绝对路径，把输出写到项目中的新目录。生成 PowerPoint 需要 Python 3.9 或更高版本和 `python-pptx==1.0.2`。两项结构检查只用 Python 标准库。`render.py` 还需要随 python-pptx 安装的 lxml，并且要能从 PATH 找到 LibreOffice 的 `soffice` 和 Poppler 的 `pdftocairo`。优先使用 Arial，若系统替换了字体，检查替代字体的字宽和行高。技能包不附带字体文件。

```sh
python3 scripts/studio.py build --only hybrid
python3 scripts/inspect_pptx.py build/hybrid.pptx --width-mm 177.8 --native --clean
python3 scripts/render.py --check --proof-px 880 build/hybrid.pptx
```

用 `python3 scripts/studio.py --list` 查看目录。按类别生成时可运行 `python3 scripts/studio.py build --category results`。六个类别为 `converters`、`analog`、`power`、`results`、`physical` 和 `library`。省略 `--only` 和 `--category` 即生成全部 42 个示例。再次生成会覆盖同名文件，手工修改的版本应另存到其他目录。只导出来源可信的演示文稿，并确认 PNG 和 PDF 与当前源文件对应。多版导出参见[比较多种构图](briefs.md#比较多种构图)。默认预览宽 1600 px。矢量 PDF 使用两倍编辑页面尺寸，在 LaTeX 中插入时应明确指定宽度。

单独出图可参阅[单栏和双栏子图](panels.md)。拆出的页面已按实际印刷尺寸设置。

| 示例名 | 修改位置 | 模型与假设 |
|---|---|---|
| `ns_sar` | `ns_sar.py` | 输入 21.10 LSB 与上次残差 0.25 LSB 相加。五次比较得到 10101，减去 21.50 LSB 的码中心，留下 −0.15 LSB 残差。红方块和蓝圆圈对比白量化误差模型下的带内功率。过采样率为 16 时两者相差 18.92 dB。 |
| `vco` | `vco.py` | 电容阵列选码和调谐电压共同确定 4.983 GHz 的载频。顺着红蓝两个节点看互补电压与支路电流。相噪采用独立的示例模型，积分区间为 100 kHz 至 10 MHz。 |
| `mixer` | `mixer.py` | 110 MHz 差分输入与 100 MHz 本振产生 10 MHz 中频。示例一级模型给出的中频峰值为 63.27 mV，对应电压转换增益为 10.00 dB。蓝色正弦是灰色差分输出的一次傅里叶分量。 |
| `bandgap` | `bandgap.py` | 1∶8 的发射极面积比决定 R1 中的电流。两项温度斜率互相抵消后，−40 至 125 °C 范围内仍有 1.90 mV 的峰峰变化。圆点为 ngspice 在空载非零工作支路上的直流采样点。该模型不描述启动和环路动态。 |
| `shifter` | `shifter.py` | 从 0.9 V 输入沿交叉耦合 PMOS 对追踪至 1.8 V 输出。在各自电源幅值的一半处读数，20 fF 负载的上升和下降延迟分别为 62.9 ps、196.5 ps。节点小波形与完整图采用同一次仿真的上升沿样本。 |
| `class_ab` | `class_ab.py` | 4 ns 时上拉和下拉管各导通 120 µA，为静态电流 30 µA 的四倍。输出级模型采用给定的互补栅压，分开展示共模检测与差分负载响应。 |
| `multiphase` | `multiphase.py` | 理想 2:1 前级给两个降压桥臂供电，母线为 4 V。开关频率 2 MHz、占空比 3/8，每个 1 µH 支路的纹波峰峰值为 468.75 mA。两路相差半周期，共用输出端的合成电流纹波为 187.50 mA。 |
| `sram` | `sram.py` | 匹配的平方律模型给出保持和读取时的静态噪声容限，分别为 354 mV 和 178 mV。直流读测试将两条位线钳在高电平。时序图中预充后位线浮置，读出差分信号，再由写驱动器施加数据。 |
| `imager` | `imager.py` | 堆叠结构、四管像素、电子转移、列读出和两次采样。SEL 保持高电平，假定完全转移并忽略采样回踢。 |
| `adc_system` | `adc_system.py` | 差分阵列从中间电平出发，依次判决并放大最后几拍。每侧含固定单元共 32C。各稳态值按电荷守恒计算，过渡过程为示意。 |
| `pll` | `pll.py` | 整数 N 电荷泵锁相环。逐项对应上下脉冲、边沿顺序、复位延时和净电荷。理想匹配电流在重叠期间相消，无源环路滤波器有两条电容支路。 |
| `quadrature` | `quadrature.py` | 低中频正交通路、残余相量、有符号复频谱和镜像抑制等值图。分清理想模型和有限含噪记录的估计结果。 |
| `interleaved` | `interleaved.py` | 两相降压电路及同步的开关节点波形、电感电流。完全抵消要求电感相等且无耦合、占空比为 50%、相差半周期、连续导通且无死区。 |
| `link` | `link.py` | 格雷码四电平信号、眼图、幅度分布、浴盆曲线和门限偏移。用模型积分求低概率事件，标明波特率、抖动、噪声和目标误码率。 |
| `register` | `register.py` | 传输门双极性控制、互补时钟、两条反馈路径、被采样数据和时钟到输出延时。互补时钟为理想信号，延时用于示意。 |
| `hybrid` | `power.py` | 两个独立降压单元共用 2.4 V 母线。理想占空比 0.75 和 0.50 分别对应 1.8 V 和 1.2 V。沿每条反馈线找到各自的驱动器，两个负载合计消耗 960 mW。 |
| `buck` | `power.py` | 理想连续导通模式（CCM）下的两个状态，D = 3/8，共用时基。忽略死区与寄生参数。 |
| `ldo_nodes` | `ldo_nodes.py` | 直接驱动 PMOS 或 NMOS，附局部电压和电流波形。可选脉冲、加载或卸载，支持单栏和双栏。参见[绘图需求指南](briefs.md)。 |
| `charge` | `charge.py` | NMOS 关断时，电荷在信号源与保持端之间的分配，以及重叠电容引起的馈通。总阶跃和两个分量采用相同电压刻度。 |
| `ldo` | `power.py` | 直接驱动 PMOS 的反馈环路和归一化响应示意 −x exp(−x)，其中 x = t/τ。临界阻尼示例与具体晶体管模型无关。 |
| `ota` | `analog.py` | 第一级输出接到 M6 栅极与米勒电容的一端。双节点模型中，电容从 0 增至 2 pF，低频极点由 636.6 降至 15.1 kHz，高频极点由 7.96 升至 29.50 MHz。 |
| `sar` | `converters.py` | 六次理想同步试探。保持输入为 0.7125 VREF 时，输出码为 101101。改变输入比例后，检查标签位置和两条坐标轴。 |
| `pipeline` | `converters.py` | 沿八个 1.5 位级跟踪同一个样本。输入 +0.41 时首级残差为 −0.18。各级子码与末端 2 位闪速结果对齐，再校正得到 10 位输出 721。 |
| `pair` | `draw_examples.py` | 匹配的弱反型差分对，尾电流源理想，归一化支路电流遵循逻辑斯蒂函数。 |
| `sampler` | `draw_examples.py` | 理想单极点采集过程，经过 ln(10) 个时间常数达到终值的 90%。 |
| `losses` | `results.py` | 损耗分项与效率均用合成数据。使用真实数据时，用工作点对应的数据替换生成的 CSV。 |
| `symbols` | `symbols.py` | 24 个分组图元，涵盖 MOS、BJT、源、无源器件、开关与布线约定。 |
| `comparator` | `comparator.py` | 11 管 StrongARM 比较器。各处 CLK 同名端口共用时钟，两对匹配预充电管，输出交叉耦合。波形包络只说明判决顺序。 |
| `amplifier` | `amplifier.py` | 折叠共源共栅放大器与共模反馈共 16 管。检测阻抗相等且放大器输入电流可忽略时，检测值为两路输出的平均值。 |
| `filter` | `filter_response.py` | 理想差分增益 RF/RIN，反馈极点为 1/(2π RF CF)。两条信号路径分别叠加标注。 |
| `chopper` | `chopper.py` | 两个换向器，输入等效失调恒定。理想分相平均后的输出残余项为 (2D − 1) A VOS。 |
| `mdac` | `mdac.py` | 以共模电平为基准的单端等效电路。电容相等、增益理想，忽略寄生参数。判决阈值为 ±VREF/4，判决结果决定所选参考电压及其符号。 |
| `interlock` | `interlock.py` | 控制指令高电平有效，理想开关瞬时切换，负载电流为正。比较重叠 4 ns 和死区 4 ns。 |
| `performance` | `performance.py` | 合成的 10 位转换器数据。静态传输和动态测试共用同一张非理想阈值表。采样率 32 MS/s，每个输入频点取一段 2048 点的相干采样记录，输入 −1 dBFS，叠加 0.18 LSB rms 噪声。 |
| `scope` | `scope_view.py` | 理想施密特振荡器。电阻 100 kΩ、电容 5 pF，阈值在电源电压的 1/3 和 2/3 处。首个高电平持续 RC ln 3，周期为 2RC ln 2。插图沿用原始时间坐标。 |
| `settling` | `settling.py` | LDO 对有限斜率负载变化的响应。二阶阻抗模型，0.33 µF、40 mΩ，负载为 5 和 105 mA。从斜坡结束计时，直到输出最后一次进入新直流电平附近的 ±2 mV 容差带。 |
| `variation` | `variation.py` | 基准电压在 −40 至 125 °C 的漂移，以及独立生成的 25 °C、TT 角失调分布，后者固定随机种子。盒式法计算温度系数时分母为 V(25 °C)。保留分布两端的尾部。 |
| `design_map` | `design_map.py` | 压摆率受限的单极点 OTA。可编辑的三维曲面和三条截线均用同一模型求解误差达到 0.1% 的时刻。 |
| `budget` | `budget.py` | 两张环图按相同顺序排列各模块。实心点表示功耗占比，空心点表示面积占比，横向距离对应两者的百分点差。总功耗为 820 µW，有源面积为 0.084 mm²。 |
| `section` | `section_view.py` | N 阱光电二极管与理想跨阻级。阴极加正电压，入射光为单色光，忽略暗电流。 |
| `matching` | `matching.py` | 1.20 × 0.96 mm 的布局规划示意图。相同的八单元阵列，节距 10 µm。在本模型中，重心重合可抵消共同的线性空间梯度。 |
| `notation` | `notation.py` | 可复制的标注样例和按最终尺寸绘制的线宽对照表。参见[标注与器件符号](annotations.md)。 |

## 复用基础图元

改绘示例前，将 `scripts` 目录复制到临时项目。坐标单位是印刷尺寸下的点，y 轴向下递增。画对称支路时修改 `side`，文字保持正向。MOS 绘图函数返回引脚字典，可直接用于布线清单。

```python
from symbols import canvas, group, fet, label, line, sub, ground
prs, shapes = canvas(height=72, width=90)
g = group(shapes, "NMOS")
pins = fet(g, 50, 36, pmos=False, side=-1)
line(g, pins["G"], (15, 36))
line(g, pins["D"], (50, 12))
line(g, pins["S"], (50, 58))
ground(g, 50, 58)
label(g, 64, 36, sub("M", "1"))
from symbols import finish_deck
finish_deck(prs).save("device.pptx")
```

`horizontal=True` 将原先的上端子转到左侧。只有实际连接第四端时才用 `bulk=True`。水平放置、栅极朝下的 PMOS 使用 `side=1`。`amp` 接收输入边的横坐标、中心纵坐标、输入侧和极性。两个输入端沿纵向偏移 ±9 pt，输出端沿前进方向偏移 34 pt。`cap` 以中心定位，两端偏移 ±2.6 pt。`switch`、`resistor` 和 `coil` 分别为 ±8 pt、±13 pt 和 ±16 pt。端口放在导线末端。组按功能命名，子组按实例命名。整条曲线用自由形状绘制。需要编辑数据单元格时，使用带工作簿的原生图表。

若使用 CSV，运行 `python3 scripts/results.py build/losses.csv build/custom.pptx --at 100`。输入列顺序如下。

```csv
mode,load_mA,output_V,conduction_mW,inductor_mW,control_mW,gate_mW,switching_mW
```

使用三个模式名，每个最多十个字符。各模式的电流和电压采样网格相同，且取值均为正。五个损耗分项均须非负，每个工作点一行。选定的电流值在每种模式下都要有记录。输出功率 Pout 以 mW 计，等于 load_mA × output_V。换成真实数据后，重新检查刻度、标签和舍入。

## 星形传输门

按返回的引脚坐标接线。`controls=False` 只隐藏默认的时钟名称，四条引线和反相圆圈仍然保留。`EN` 与 `EN_BAR` 分别接同一个使能信号及其反相。对于低电平跟踪的锁存器，上端接反相时钟，带圆圈端接原时钟。反馈传输门的两条时钟线对调。

```python
from symbols import canvas, group, tg, line, circle, label, finish_deck

deck, root = canvas(90, 132)
cell = group(root, "CMOS sampling gate")
pins = tg(cell, 66, 45)
for name, x in [("A", 25), ("B", 107)]:
    line(cell, pins[name], (x, 45))
    circle(cell, x, 45)
    label(cell, x, 35, name)
finish_deck(deck).save("sampling_gate.pptx")
```

## 各项检查的适用范围

`check_wiring.py` 读取 `comparator`、`amplifier`、`ldo_nodes`、`ota`、`pair`、`sampler`、`mixer`、`bandgap` 和 `shifter` 生成的 JSON。对新设计，应根据可信的引脚清单独立填写 `expected`。用 `pins` 指定精确的整数坐标，`wires` 指定正交折线，`dots` 标出真实连接点，`rails` 可选，用于指定电源轨样式。器件的不同端子分别记录。每个预期网络名对应图上一片连续相连的导线。异地同名端口或分开绘制的地符号应分别使用独立的键，再人工核对其逻辑等价性。

```json
{"expected":{"A":"net","B":"net","C":"net"},
 "pins":{"A":[0,5],"B":[8,5],"C":[4,0]},
 "wires":[[[0,5],[8,5]],[[4,0],[4,5]]],"dots":[[4,5]]}
```

两条线在内部交叉且没有连接标记时互不相连。端点触及另一条线、显式连接点和引脚都表示相连。T 形分支缺少连接点、导线重叠、有悬空端、不同网络误连或网络开路都会导致检查失败。无连接的交叉处不要把导线分段。装饰路径不得写入布线清单。该检查只核对提供的几何信息与引脚列表，无法解析 SPICE、识别图片、仿真开关或代替电气签核。

`inspect_pptx.py` 统计幻灯片对象和直接设置的字号。`--native` 要求文件包含分组、原生形状和文本，且没有图片对象。含照片的混合图应省略这一选项。`--clean` 检查是否含有演讲者备注文字。此项检查不能全面覆盖隐藏元数据、图片填充、继承样式、分组变换和视觉重叠。请在渲染后的 PDF 中核对排版。可编辑 PPTX 使用原生下标文本。Impress 会把下标缩小到约 58%，渲染器使用临时文稿补偿这一变化。可用 `--sub-scale 1` 关闭补偿。还要在目标机器上检查输出。

`--width-px 1600 --proof-px 880` 直接从矢量 PDF 导出完整 PNG 和额外的 `.proof.png` 校样。`--check` 还需要 pdftotext、pdffonts 和 pdfimages。它会检查 PDF 是否为单页、文字能否选择、字体是否嵌入、文字是否越界、是否含图片，以及 PNG 是否有内容、完全不透明且边缘为白色。渲染器还会拒绝幻灯片文字和 PDF 提取文本中的中文及其他不支持的文字。措辞、转曲字和位图内的文字要人工复核。工具无法确定指定字体是否被替换，也无法发现所有内部碰撞。包含照片或栅格图时省略 `--check`。交付前再检查字体名称、密集标签、细虚线和实心连接点。

每次修改布局后都要重新渲染，查看导出的校样和对象清单。若图将用于论文，还需按实际插入宽度检查排版后的插图、图注和相邻页面。
