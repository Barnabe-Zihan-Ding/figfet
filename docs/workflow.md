# Inside FigFET

[Home](../README.md) · [简体中文](zh-CN/workflow.md) · [Setup](setup.md) · [Animated view](media/workflow.gif) · [Code](../tools/demo.py)

![The drawing workflow with three inputs to the composition stage and a feedback path from review](media/workflow.png)

The agent interprets a request and makes drawing decisions. The Python modules supply reproducible geometry, electrical checks and export tools. The animation traces the modules that turn a brief into editable artwork.

| Stage | Work | Implementation |
|---|---|---|
| Read the brief | Establish the figure's claim, source evidence and column width. Decide whether the reader needs topology, event order, or a numerical result. | [Brief guide](../skills/ic-paper-figures/references/briefs.md) |
| Choose the view | Select a figure type, device conventions and scaled strokes. The three paths in the diagram are inputs to one composition. | [Template selection](../skills/ic-paper-figures/scripts/studio.py) · [Symbols](../skills/ic-paper-figures/scripts/symbols.py) · [Style](../skills/ic-paper-figures/references/style.md) |
| Compose | Lay out nets, devices, labels and actual traces as independent PowerPoint groups. Recompose alternatives from the same inputs. | [Register builder](../skills/ic-paper-figures/scripts/register.py) · [Review sheet builder](../skills/ic-paper-figures/scripts/options.py) |
| Check and refine | Compare line endpoints with declared pins when a map exists. Inspect object types and text, render the page, then examine the proof at final size and enlarged. Fix the source and recheck. | [Wiring](../skills/ic-paper-figures/scripts/check_wiring.py) · [Slides](../skills/ic-paper-figures/scripts/inspect_pptx.py) · [Proofs](../skills/ic-paper-figures/scripts/render.py) |
| Export | Save the grouped PPTX, vector PDF and PNG. Keep the pin map or data that supports the drawing. | [Editable example](../examples/register.pptx) · [PDF](../examples/register.pdf) · [PNG](../examples/register.png) |

The three choices on the left feed the same drawing. The center shows placement, routing and labeling in sequence. The amber path takes a failed check back to composition. After a second check, the green paths carry the drawing to all three file formats. The symbol icon comes from the [transmission gate](../examples/register.pdf) used in the device library.

## Make your own revision

> Use $ic-paper-figures to draw the attached circuit. I want a reader to follow the first discharge to the final decision. Keep my transistor names and use the same colors for a node in the schematic and time plot. Give me three alternatives at 177.8 mm.

Once the agent returns a comparison sheet, choose a version and identify one change. For example, “Keep B. Move the clock label off the gate lead and retain the time scale.” The alternatives stay separate from the revised drawing.

For reproducible command-line examples, see [the setup guide](setup.md) and [layout presets](../gallery/options/README.md).

## Standalone panels

Select one or more views by letter. `--columns both` produces native pages at the two print widths. See [individual panels and custom revisions](../skills/ic-paper-figures/references/panels.md).

```sh
python skills/ic-paper-figures/scripts/studio.py --only vco --panel list
python skills/ic-paper-figures/scripts/studio.py build/tank --only vco --panel a --columns both --render
```
