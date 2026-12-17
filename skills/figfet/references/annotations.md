# Annotation and symbol recipes

## Assign one job to each stroke

Use these values at the placed width. The helper handles the 2× editing canvas. Generate `notation` and `symbols` to copy complete native groups into an existing PowerPoint file. For a single column, recompose the panels on a 252 pt grid.

| Meaning | Width / head length in pt | Helper or setting |
|---|---|---|
| Grid or projection | 0.48 major, 0.33 minor | `plot_grid.draw_grid` for axes. Keep projections near 0.45 pt. |
| Reference, phase split or threshold | 0.55 | `dashed` |
| Difference between two limits | 0.60 / 3.6 | `annotate(..., "dimension")` with two heads |
| Label pointing to a sample | 0.62 / 3.4 | `"leader"` |
| Electrical conductor | 0.75 nominal, 0.68–0.82 by density | `line` or `route` |
| Architecture or flowchart arrow | 0.80 / 4.3 | `"flow"` |
| Small signal-direction marker | 1.05 / 4.6 | `"signal"` on a logic or feedback branch |
| Current in a branch | 1.05 / 4.6 | `"current"` beside the branch |
| Larger current in a supported comparison | 1.65 / 5.6 | `"stronger"` with an inequality or values |
| Full signal or energy path | 1.76–1.79 / 5.95 | `signal_path` with 2.65 pt rounded turns |
| Pass or fail symbol | 1.76 | `verdict`, drawn as vector segments |

### Keep the information flow independent of connectivity

1. Place all devices and draw the electrically correct black network. Mark real junctions. Keep the same anchors while comparing two states. Draw completely inactive paths in gray when needed.
2. Reserve 6–9 pt parallel to a conductor for a full-width path. Leave extra space for its 5.9 pt wide arrowhead. A paired forward/return loop needs two lanes, preferably 9–11 pt apart. See `filter_response.py`. Use one broad path only where it explains a mechanism. Keep actual conductors square. Round only the colored overlay, including on return legs. No hops at crossings.
3. Assign colors consistently. Use orange for charge and blue for delivery, red and blue for opposed or paired paths, and black for unremarkable conductors. An arrow over a MOS gate means information flow. Keep it visibly distinct from a current arrow. A thicker discharge arrow needs an electrical reason. Avoid implying a calibrated magnitude from thickness.
4. Keep phase bands behind traces and local highlights behind devices. Use solid pale fills from the annotation palette to make PDF export predictable. A red cross and green check need text stating the criterion. In `interlock` the check certifies only nonoverlap of ideal commands. For a missing block use a light ghost outline or a gray switch with a cross. Leave the physical device visible if it still exists.
5. For a quantitative arrow, derive both endpoints in data coordinates, then offset the arrow onto a clear dimension line with two short projections. Label the interval units. Use one head for a leader. If the head would cover the event, put the label outside with a dot at the true coordinate.

```python
from symbols import (canvas, group, annotate, signal_path, shade, verdict,
                     finish_deck, BLUE, RED, ORANGE)

prs, root = canvas(96, width=252)
g = group(root, "Signal annotations")
shade(g, 16, 11, 52, 32, good=True)
signal_path(g, [(24, 35), (24, 19), (60, 19), (60, 35)], BLUE)
annotate(g, (86, 14), (86, 43), "stronger", BLUE)
annotate(g, (109, 14), (109, 43), "current", ORANGE)
annotate(g, (135, 29), (180, 29), "dimension")
verdict(g, 208, 29, False)
verdict(g, 230, 29, True)
signal_path(g, [(18, 66), (231, 66)], RED)
finish_deck(prs).save("arrows.pptx")
```

## Review the device before wiring it

| Primitive | Physical interpretation | Verification |
|---|---|---|
| `fet` | S, D, G and optional B anchors. Select `side` for the gate. `horizontal=True` turns the terminal axis. `reverse=True` swaps the direction along that axis. | N-channel source arrow points away from channel, P-channel toward it. The arrow follows S under every reflection. The fourth lead leaves the channel midpoint. Record omitted well ties separately. |
| `tg` | Default CMOS transmission gate. The star uses two interlocking open triangles. A and B are bilateral. EN drives the NMOS above. EN_BAR drives the PMOS at the lower bubble. | Conducts with EN high and EN_BAR low. Keep real leads on both controls. Leave triangle crossings unmarked. `vertical=True` rotates the pins clockwise by 90° and keeps lettering upright. |
| `tg_devices` | Expanded parallel NMOS and PMOS for a device detail. | Wire the two gates to complementary phases. Check the well bias and A/B ordering against the star. |
| `diode` and `bjt` | Diode bar is K. E carries the BJT arrow. | NPN points out, PNP in. In the buck dead interval the low diode anode is at ground. |
| `amp` and `comparator_symbol` | `plus_top` locates the positive input independently of `side`. A step mark identifies a comparator. | Perturb one input. Verify gain sign, drive polarity and whether a decision clock is required. |
| `switch`, `circle` and `dot` | Plain switch contacts and ports are hollow. True junctions are filled. | Call `finish_deck(prs)` before saving to lift contact rings above leads in each group. Check inter-group occlusion at zoom. |

The test suite reads source-arrow vertices in DrawingML for 16 MOS orientation combinations. Applying a separate PowerPoint flip to a finished group can still change text and terminal interpretation. Check the placed drawing again.
