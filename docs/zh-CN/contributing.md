# 参与开发

[简体中文首页](../../README.zh-CN.md) · [English](../../CONTRIBUTING.md) · [安装与配置](setup.md) · [选图盲测](evaluation.md)

请使用原创电路，数据应能根据解析模型复现，或明确标注为合成数据。报告问题时，附上能复现问题且可公开的最小引脚清单或 CSV、渲染引擎、字体替换情况、目标栏宽和显示问题的局部截图。请勿在问题报告或代码提交中包含未公开的稿件、器件模型、网表、访问凭据和未发表的测量数据。

## 修改符号或添加插图

1. 在 `skills/ic-paper-figures/scripts` 目录下修改代码。端点坐标使用印刷尺寸下的点数。调整 MOS 符号时，检查函数返回的 D/G/S 引脚和栅极的两种朝向。新增颜色时先确定含义，所有表示同一物理量的子图都应遵循这一约定。
2. 在 `studio.py`、Makefile 和[模型说明](references/templates.md)中登记新示例。按功能为各组命名。为电路必须满足的关系编写测试，并加入一个刻意构造的错误用例。若声称获得了门级或模拟电路仿真结果，需另附证据。
3. 运行 `make render`。按实际宽度查看每幅改动过的图，再放大检查。只将审核过的输出及对应的合成数据 CSV 或布线 JSON 从 `build` 复制到 `examples`。核对波形单位、采样位置、触点标记、支路极性、只需一次转弯的布线、文字基线和线宽。
4. 运行 `make test`。重新生成测试比较幻灯片 XML，忽略压缩包时间戳。系统字体和 LibreOffice 版本不同，渲染后的像素也可能不同。合并前要检查实际导出结果。同步更新中英文两份 README，并说明哪些文件需要重新生成。
5. 只发布已获授权的文件。检查 PPTX 备注与元数据、本地路径、PDF 属性和新增测试样本的来源。确认独立安装的技能无需仓库中的其他文件也能运行。

提交拉取请求时，附上修改前后的图、目标宽度、模型假设和验证命令。

## 发布画廊

每个示例名只在 `CATEGORIES` 中登记一次。在指南中写明模型，并在所属类别的 `gallery/*.md` 页面中加入预览图、PDF、可编辑文件和生成脚本的链接。`EXAMPLES` 的顺序与分类列表保持一致。

发布前如需重新生成带书签的图册，请在常规构建依赖之外安装 PyMuPDF，再运行 `python tools/proof_book.py`。图册中每页插图的宽度为 177.8 mm。同步更新两种语言的分类页面，再运行 `python tools/gallery_covers.py` 生成各分类封面。独立技能与常规持续集成检查均无需安装 PyMuPDF。

## 重新生成演示动画与发布包

首页动画展示制图流程，器件图标直接读取 `symbols.tg` 生成的两个三角形、导线和反相圆圈。深色流程图使用独立于论文插图的配色。若需重新渲染动画，先安装常规依赖，再从仓库根目录执行下列命令。字体优先选用 Avenir Next 和 Menlo，也可使用 DejaVu Sans 和 DejaVu Sans Mono。

```sh
python -m pip install resvg-py==0.5.0 "Pillow>=10"
python tools/demo.py --still 1.25 --width 1440 --output docs/media/workflow.png
python tools/demo.py
python tools/package_skill.py
```

ZIP 只包含技能本体、两个图标文件和 MIT 许可证。对照预期清单核对压缩包内容，并在干净的环境中测试解压后的副本。准备发布时，运行 `make test` 和 `make render`，检查中英文两份 README 及各主题链接是否有效，并按 GitHub 页面正文的实际宽度查看动画。
