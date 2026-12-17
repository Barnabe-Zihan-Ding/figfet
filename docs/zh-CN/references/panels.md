[简体中文首页](../../../README.zh-CN.md) · [English](../../../skills/ic-paper-figures/references/panels.md)

# 按单栏或双栏单独导出子图

“只要蝴蝶曲线”“把 (b) 拎出来做单栏”“把位单元和时序各出一张”都可以直接说。智能体先在选定版本中核对图义和标号，按指定宽度导出，保留原稿。没有指明栏宽时可同时提供两版。

## 内置示例

在技能目录执行下列命令。第一条列出可选视图。没有印刷标号时按阅读顺序编号。锁存器的器件、引线、信号箭头等可能分属多个组，导出时要一并保留。

```sh
python3 scripts/studio.py --only pipeline --panel list
python3 scripts/studio.py build/chain --only pipeline --panel a --columns both --render
python3 scripts/studio.py build/cell --only sram --panel a,c --columns single --keep-letter --render
python3 scripts/studio.py build/rf --only vco --panel all --columns double
```

- `--panel` 接受单个字母、逗号分隔的多个字母、`all` 或 `list`。命令行默认单栏。`both` 一次生成两种宽度。不同轮次使用新目录。只需 PowerPoint 时去掉 `--render`。
- 子图的原生页面按 **1:1** 印刷尺寸生成。单栏 252 pt（88.9 mm），双栏 504 pt（177.8 mm）。完整示例使用两倍编辑画布。拆出的子图无需再次缩小。JSON 清单记录宽度、最小显式字号和是否需要重排。
- 默认去掉标题前的原子图字母。`--keep-letter` 保留已有的印刷标号。若编号改变，要同步核对正文引用和图注。仅用来选择视图的字母无需印在图里。
- 宽图根据版面调整布局。流水线 ADC 在第四级后换行，配套时序改成逐拍表，寄存器将主从锁存器上下排布，SRAM 保留共用时间轴上的读写事件。

## 自定义图和人工改稿

内置命令会重新生成示例。涉及用户数据、手工编辑过的 PPTX 或用户选中的某一版时，先找到该版本的源文件。将每幅子图的组件命名分组，补齐独立坐标、图例和参考信号。对于只有一页、由原生形状组成的两倍编辑画布，可用 `panels.isolate` 处理副本。按实际分组传入从零开始的顶层序号，包含所需的共用对象。

```python
from pptx import Presentation
from panels import isolate

for width in ("single", "double"):
    deck = Presentation("approved.pptx")
    result = isolate(deck, "custom", "b", width, indices=(1, 2))
    result.save(f"detail_b_{width}.pptx")
```

需将技能的 scripts 目录加入 Python 导入路径。若分组已缩放、含外部图表或图片，或源画布倍率不同，应回到实际绘图源文件重排，或按原始数据重画所选子图。不能把内置示例替换进用户的图中。

## 交付检查

按真实栏宽并排查看，核对坐标范围、极性、器件编号、偏置条件、端口、图例和必要参考信号。检查原边界是否留下悬线。字号检查通过后仍要目检字形、下标、端口间距和线宽，过密时重新排版。再次执行[原生与矢量检查](templates.md)。
