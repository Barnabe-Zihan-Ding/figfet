# Inside FigFET

[Home](../README.md) · [简体中文](zh-CN/workflow.md) · [Setup](setup.md) · [Animated view](media/workflow.gif) · [Code](../tools/demo.py)

![The drawing workflow with three inputs to the composition stage and a feedback path from review](media/workflow.png)

The agent interprets a request and makes drawing decisions. The Python modules supply reproducible geometry, electrical checks and export tools. The animation follows a stacked CMOS sensor through those stages.

| Stage | Work | Implementation |
|---|---|---|
| Read the brief | Establish the figure's claim, source evidence and column width. Decide whether the reader needs topology, event order, or a numerical result. | [Brief guide](../skills/ic-paper-figures/references/briefs.md) |
| Choose the view | Select a figure type, device conventions and scaled strokes. The three paths in the diagram are inputs to one composition. | [Template selection](../skills/ic-paper-figures/scripts/studio.py) · [Symbols](../skills/ic-paper-figures/scripts/symbols.py) · [Style](../skills/ic-paper-figures/references/style.md) |
| Compose | Lay out nets, devices, labels and actual traces as independent PowerPoint groups. Recompose alternatives from the same inputs. | [Stacked sensor builder](../skills/ic-paper-figures/scripts/imager.py) · [Review sheet builder](../skills/ic-paper-figures/scripts/options.py) |
| Check and refine | Compare line endpoints with declared pins when a map exists. Inspect object types and text, render the page, then examine the proof at final size and enlarged. Fix the source and recheck. | [Wiring](../skills/ic-paper-figures/scripts/check_wiring.py) · [Slides](../skills/ic-paper-figures/scripts/inspect_pptx.py) · [Proofs](../skills/ic-paper-figures/scripts/render.py) |
| Export | Save the grouped PPTX, vector PDF and PNG. Keep the pin map or data that supports the drawing. | [Editable example](../examples/imager.pptx) · [PDF](../examples/imager.pdf) · [PNG](../examples/imager.png) |

The animated die stack uses the first three native groups from the [sensor drawing](../examples/imager.pdf). Its blue and amber paths show the progression between modules and the return from review to composition. The reviewer checks spacing and circuit behavior against the design.

## Make your own revision

> Use $ic-paper-figures to draw the attached circuit. I want a reader to follow the first discharge to the final decision. Keep my transistor names and use the same colors for a node in the schematic and time plot. Give me three alternatives at 177.8 mm.

Once the agent returns a comparison sheet, choose a version and identify one change. For example, “Keep B. Move the clock label off the gate lead and retain the time scale.” The alternatives stay separate from the revised drawing.

For reproducible command-line examples, see [the setup guide](setup.md) and [layout presets](../gallery/options/README.md).
