# Redraw a paper schematic

Read [the print style](style.md), [circuit conventions](circuits.md) and [routing](routing.md) before placing a device. Treat the source drawing and the style reference as separate inputs. A request to improve an uploaded schematic selects FigFET styling by default. Honor an explicit request to match a different style or to change only one item.

## Recover the circuit

1. Read the whole source at its intended width. Enlarge junctions, mirror ties, arrows and gate leads. Write a source table with one row per visible instance and one net per terminal. Keep the identifiers, polarity, ratios and phase names. Preserve a mapping for any renaming. Record unresolved endpoints outside the art. Never invent a body tie, clock, value or simulated response.
2. If the author also supplies a netlist, check discrepancies against it using [structural import](netlist.md). Preserve an ambiguous region for review when it would change connectivity. If only the image is available, compare to the visible terminal table, and state that scope when handing off. The skill does not automatically extract a trustworthy netlist from pixels.
3. Rebuild in a fresh folder using grouped native primitives from `symbols.py`. A raster pasted into a slide cannot provide editable gates or verifiable conductors. Keep the original intact. Never publish third-party artwork or private circuit files as examples.

## Recompose at publication width

- Start with the path the reader follows. Align related gates and drains on common tracks and center mirror pairs around their tie. Reserve each branch's actual width including identifiers, nearby passives and the terminal circle. A load network can require more room than an amplifier. Never divide the width into equal stage boxes by default.
- Give shared rails a small overhang at both ends. Use a short straight return for a local loop. Reserve an outer track for the one feedback path that matters most. For independent long returns, consider matched open ports with the same unique name and a visible lead at both ends. Keep a continuous line where loop closure is the point of the figure. No wire hops, dots at unconnected crossings or labels sitting on bends.
- Preserve the electrical explanation with the fewest necessary marks. Keep device IDs, pin names, ratios, relevant arrows and local compensation elements. Put circuit names, cause-and-effect chains, summaries and interpretation in the caption or surrounding text. No title strip, gray stage dividers, bottom key or tutorial footer unless requested. Keep option letters on the review sheet only.
- Compare multiple structural alternatives at the same width for an open design. Reconsider routing, banking or the level of hierarchy. Respect an explicit request for one figure or a local correction.

## Use exact ink

Import `INK, BLUE, RED, ORANGE` from `colors.py`. Use the native symbols and lowered text runs. Do not substitute PowerPoint theme colors or sample the image. The [style table](style.md) defines the print weights. Use 7.65 pt upright Arial Bold on the placed drawing, 0.75 pt conductors, 1.35 pt channels and gates, and 1.45 pt supply bars. Use the named arrows in `annotate`. Reserve the heavier dynamic arrow for a change in magnitude.

| Meaning | Path and nearby label | Export flag |
|---|---|---|
| One tracked mechanism | Blue `#0000FF` | `--paths signal` |
| Opposite directions, such as sourcing and sinking | Red `#EE0000` and blue `#0000FF` | `--paths opposed` |
| Two coordinated transfers | Orange `#EA700D` and blue `#0000FF` | `--paths paired` |
| Connectivity alone, without a path claim | Black structure | Omit `--paths` |

Color the relevant conductor or arrow and its direct label in the same ink. A common gate or output shared by two actions can stay black. Keep distinct labels or arrow directions legible in grayscale. With a reviewed netlist view, `highlight` and `contrast` apply blue and red to disjoint nets.

## Require the native check and a rendered proof

Set `S` to the installed scripts directory. Replace the width and role to suit the figure. At 88.9 mm reflow a wide source into a one-column design.

```sh
S="$FIGFET/scripts"
python "$S/artwork_audit.py" build/figure.pptx --width-mm 177.8 --paths opposed
python "$S/render.py" --circuit --width-mm 177.8 --paths opposed --width-px 2400 --proof-px 880 build/figure.pptx
```

Check plain elbows for stray junction dots. At a MOS gate, if a long outer loop returns to nearly the same row, try moving the two endpoints onto a shared track. Check for an intervening device, paths that must cross without contact and branches on the return. A visually short route can be electrically wrong. The checker flags simple three-leg returns after a gate extension and two-arm corners on recognized native wires. It never rewires a circuit.

The circuit export checks native ink, named symbol geometry, text, likely detached explanations and the selected color pair. It checks the matching PDF for selectable embedded text, raster objects and likely collisions. It checks the PNG margins before replacing previous exports in the same directory. Fix problems in the generator and rerun. Without a renderer, report the missing proof and share only what was actually checked.

When an exception is justified, use `render.py --check` in a review folder and run `artwork_audit.py` with `--pdf` and the specific `--allow header`, `--allow separator`, `--allow footer`, `--allow annotation` or `--allow return` needed. Reserve the latter for a deliberate feedback path after checking the more direct option. Review each exception. For another explicitly approved palette or a composite plate, use [the general proof workflow](proofs.md) and compare with that target.

Check each candidate at inclusion width and enlarged. Inspect all gate extensions, no-dot crossings, label gaps, return paths, arrow meanings and voltage polarity. Run [the mapped wiring checks](routing.md) separately. A color match cannot prove what a current does. Keep the terminal record and verification notes outside the clean PDF.
