# Standalone panels at print size

When someone asks to “pull out the butterfly curve”, “make (b) one column” or “give me just the cell and timing”, work from the selected revision. Match the description to the drawing and the letters before exporting. Respect requests for one width or one format. If no width is specified, offer both sizes in one delivery. Keep the original intact.

## Built-in figures

Run from the skill directory. List the views before choosing. Some diagrams have named groups in reading order without printed letters. One view can span multiple groups, for example a latch, its wires, gate leads and current arrows.

```sh
python3 scripts/studio.py --only pipeline --panel list
python3 scripts/studio.py build/chain --only pipeline --panel a --columns both --render
python3 scripts/studio.py build/cell --only sram --panel a,c --columns single --keep-letter --render
python3 scripts/studio.py build/rf --only vco --panel all --columns double
```

- `--panel` accepts a letter, a comma-separated list, `all` or `list`. The CLI defaults to `single`. The agent can pass `both`. Use a fresh directory for every revision. Omit `--render` for PowerPoint only.
- Each output has a native **1:1** canvas. Single is 252 pt (88.9 mm) and double is 504 pt (177.8 mm). The complete example decks use a **2×** working canvas. Do not halve the exported panels again. A JSON manifest records width, smallest explicit run size and a reflow flag.
- Standalone views omit the leading panel letter by default. `--keep-letter` retains an existing printed letter. Review the caption and cross-references when numbering changes. A letter used only for selection need not be printed.
- Compact versions of wide circuits and timing strips change the layout. The pipeline chain folds at the fourth stage and its timing becomes a cycle table. The register places the two latches vertically. The SRAM read and write events stay on a common time axis.

## Custom figures and edited files

The stock CLI **regenerates examples**. For personal data, an edited deck or a selected alternative, use the actual source. In a custom builder, name each view and group its shapes. Rebuild the relevant views with their own axes, keys and references. Use `panels.isolate` on a disposable copy if the page is a native one-slide FigFET working drawing. Supply zero-based top-level indices explicitly, including any shared references.

```python
from pptx import Presentation
from panels import isolate

for width in ("single", "double"):
    deck = Presentation("approved.pptx")  # fresh 2x source for each pass
    # Example only. Inspect group names and membership first.
    result = isolate(deck, "custom", "b", width, indices=(1, 2))
    result.save(f"detail_b_{width}.pptx")
```

Use the scripts directory on the Python import path. Groups must have identity transforms. For rescaled groups, external charts, pictures or different page scales, return to the source drawing or redraw the selected panel. Keep any original data intact. Never substitute a gallery example for a user's figure.

## Final review

Check the two proofs side by side at physical size. Preserve axis ranges, scales, polarities, device identifiers, bias conditions, endpoint names, marker keys and any shared reference required to interpret a view. Avoid leaving a wire terminated at a former crop boundary. Rebuild overly dense views even if the type-size check passes. Inspect the actual letterforms, subscripts, pin spacing and line weights. Run [the native and vector checks](templates.md) again. Only the user’s requested figure and width belong in the delivery.
