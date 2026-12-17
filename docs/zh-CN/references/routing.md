# 对称布局、布线与成图回读

## 先核对电路

从原理图或网表独立整理端子顺序、衬底、共享节点、输入极性、负载和工作状态。图和清单使用同样的名称。视觉参考仅用于确定画法。不要为了对称而虚构端口或波形。

1. 匹配管以同一条轴为基准。预留编号和标注空间，保留 PMOS 源极箭头、互补控制和真实的栅极引线。栅极外接的第一段直线至少 6 pt。加粗电源线两端都应超出最外侧竖线。
2. 先尝试直连，再尝试一次转弯。把其他网络的线段和器件外框交给布线器。确需跨线时，明确安排两条连续无点的直线。交叉位置不可引入端点、转角或跨线半圆。真实分支点必须写进独立清单。
3. 按阅读顺序试放文字。候选位置全部冲突时，增加留白。不可用白色文字背景掩盖导线。

将技能目录下的 `scripts` 放入 Python 搜索路径。以下几何例子使用印刷点。`place_pair` 按给定间距顺序检查两侧外框。`route_path` 在候选正交路径上优先减少拐点，再缩短线长。`occupied` 与 `wires` 都接收线段列表，每个线段含两个端点。

```python
from routing import place_pair, route_path, mirror_path, place_label

centers = place_pair(126, 90, [84, 96], size=(36, 26), bounds=(10, 10, 242, 140))
left = route_path((14, 90), (69, 90), boxes=[(32, 78, 48, 98)],
                  clearance=4, bounds=(8, 60, 110, 120))
right = mirror_path(left, 126)
label = place_label((18, 9), [(40, 102), (40, 113)],
                    wires=list(zip(left, left[1:])), bounds=(8, 60, 110, 120))
```

若另一侧障碍物不对称，须检查镜像后的路径，必要时单独布线或同时移动两只器件。仅在预留共用走线或规定栅极接入方向时使用 `via`。搜索范围限制在当前电路。程序只能检查已提供的障碍和候选位置，排不下时应重新布局。

## 回读 PowerPoint

```sh
S=skills/figfet/scripts
python "$S/studio.py" build --only mixer
python "$S/verify_drawing.py" build/mixer.pptx --example mixer
python "$S/render.py" --check --proof-px 880 build/mixer.pptx
python "$S/print_audit.py" build/mixer.pptx --width-mm 177.8 --pdf build/mixer.pdf --strict
```

程序在临时目录中生成独立对照稿。内置整图支持 `pair`、`sampler`、`ota`、`comparator`、`amplifier`、默认参数的 `ldo_nodes`、`mixer`、`bandgap` 和 `shifter`。自有图稿要保留独立的已审定版本。

```sh
python "$S/verify_drawing.py" revision.pptx --approved master.pptx --spec master.json
```

- 在 `Conductors` 组内用 `Conductor` 绘制原生直线，用 `Junction` 绘制实心节点。以实例名命名每组 MOS，使用 `fet`，其他图元置于该层之外。早期示例也支持 `Wire` 和 `Supply rail`。[接线表格式](templates.md)中的可选正整数 `scale` 表示每印刷点的网格数。`mirrors` 内的 `["M1.G","M2.G",126]` 表示两个栅极绕 x = 126 镜像。
- `electrical` 报告真实导线和节点的差异、MOS 的 D/G/S 端移动、对称关系破坏以及从成图重建的连通性问题。其他端点依据已审定清单。即使连通性不变，改线仍需检查。同名地线或时钟端口可以是图中分开的岛。
- `review` 按图元编号核对文字、几何、样式、绘制顺序和分组。仅对调 StrongARM 输入端口文字也会触发。办公软件另存时可能重写对象编号或样式。须结合[印刷差异图](proofs.md)检查。两栏中任一非空均返回失败状态。遇到不支持的分组变换或效果会停止检查。
- 检查通过只说明在支持范围内与定稿一致。原始清单、极性、省略的端子、模型和工作条件仍需独立核对。不得用待查版本覆盖基准。拆出的子图应使用各自基准，也可以先检查整图再人工复核裁切结果。

## 复现三套教学电路

直接绘图读取随包数据。重新计算时安装 ngspice，在工作目录执行下列命令。随包数据使用 ngspice 46 生成。各命令在临时目录运行，结果输出到标准输出。先核对数值再更新图稿。导出 PPTX 同名的 `.json` 是接线清单，采样数据使用 `_samples.json` 或 `.csv`。

```sh
mkdir -p replay
python "$S/sample_mixer.py" > replay/mixer_samples.json
python "$S/sample_bandgap.py" > replay/bandgap.csv
python "$S/sample_shifter.py" > replay/shifter_samples.json
```

| 电路 | 复核依据与读图顺序 |
|---|---|
| [Gilbert 混频器网表](../../../skills/figfet/scripts/mixer.cir) | [UCSB 讲义第 20 页](https://web.ece.ucsb.edu/yuegroup/Teaching/ECE219Winter2013/Lecture%20slides%20and%20notes/ECE219-Lec8-Mixer.pdf#page=20)。NMOS 衬底接地。先检查导通管对，再看差分输出正负号。从 100 ns 开始，每 25 ps 取一点，共 4000 点，排除末尾重复点。单边峰值除以 20 mV 差分输入峰值。蓝色时域曲线为傅里叶分量。 |
| [带隙基准网表](../../../skills/figfet/scripts/bandgap.cir) | [工作原理](https://seas.ucla.edu/brweb/papers/Journals/BRSummer16Bandgap.pdf)。支路电流增大时，正端电压相对负端上升，PMOS 栅压升高后电流回落。用非零工作支路上 166 个温度点的有限增益直流仿真核对理想解析式。未建模启动和动态稳定性。 |
| [电平转换器网表](../../../skills/figfet/scripts/shifter.cir) | [交叉耦合结构图 1(a)](https://www.jstage.jst.go.jp/article/elex/advpub/0/advpub_23.20260084/_pdf#page=3)。反相输入驱动 M5，直接输入驱动 M6。两个电压域分别用 0.45 和 0.90 V 判定边沿，九档负载覆盖 5–80 fF。图中省略的 B、X、Y 节点对地电容分别为 6、8、8 fF。衬底接各自电源轨。 |

三个案例采用自拟参数和一级 MOS 模型，适合解释电路与检验画法。它们无法预测实际硅片性能、器件耐压或版图后仿结果。
