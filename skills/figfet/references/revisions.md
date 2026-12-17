# Selecting, refreshing and reusing measured values

Keep each figure folder intact. An edited PPTX is a separate working copy. Start from the [measurement guide](measurements.md) for column definitions and units. Review any [circuit changes](circuit_review.md) before carrying numerical results forward.

## Select compatible records

```sh
S=skills/figfet/scripts
T=research/transfer
python "$S/plan.py" "$T/nominal.json" "$T/loaded.json" "$T/reversed.json" --factor load_f
```

With the example records, only the first two isolate load. The third changes input polarity. Without a factor the planner lists each admissible single change. It reads raw CSV/TSV headers as unconfirmed suggestions and JSON definitions as declared measurements. It evaluates all unordered pairs of defined runs. Split a large archive into comparable groups first. Unreadable records appear in the report and set a nonzero exit status. No numerical ranking chooses a favorable corner. Review any unrecorded differences before calling a comparison controlled.

## Update a plotted run

```sh
python "$S/publish.py" "$T/nominal.json" build/first --width transactions
cp build/first/figure.pptx build/annotated.pptx
# Adjust annotation placement in the copy, then export the next revision.
python "$S/revise.py" build/first "$T/loaded.json" --edited build/annotated.pptx --out build/second --render
python "$S/revise.py" build/second "$T/loaded.json"
```

- The last invocation rebuilds from the supplied record, reads back the actual native marks and verifies the figure, source, metrics, caption and declared edits. Keep the code and dependency versions with the study. Rebuilding on a different release can produce a conservative difference.
- Use `--compare second.json` for the second run of a two-record plot. If the factor values behind the legend keys have changed, use a new comparison and fresh keys. A change in analysis, stage, sign, observation definition or available evidence merits separate review.
- The merge compares the prior generated layout, the author's version and a fresh plot. It transfers local moves of the quantity, metric, abscissa title or legend text, and direct single-run text colors in the study palette. The script limits moves to 12 pt horizontally and 3 pt vertically at placement. Keep each key beside its own line sample inside the axes. Each legend entry keeps its assigned series color. A move combined with an unsupported fill or alignment change requires manual review. For phase noise, build a fresh plot when the carrier, offset limits, region boundaries or spur policy change. The refreshed layout must leave the complete entry clear of traces. Inspect the output with `--render` at the intended width. A saved `generated.pptx` keeps cumulative edits separate from automatic placement for later refreshes.
- Changed numbers, tick labels, curves, structure and unsupported styling require review. The old files survive any failure. An application that rewrites native XML can also cause a review stop. The tests use programmatic edits of original native objects. Do not infer universal PowerPoint compatibility. Keep manual prose outside the generated folder. A hash records the exact file used. It cannot establish whether the author assigned the correct provenance.
- Keep both source records with the resulting `figure.json`. Its `revision` entry lists changed metric values, definitions, file fingerprints and transfers. Placement deltas use PowerPoint EMUs on the 2× editing canvas.

## Bind a repeated number to its source

Create `build/paper.json` with paths relative to this file.

```json
{
  "template": "draft.in",
  "figures": {
    "ota": {"folder":"second","inputs":["../research/transfer/loaded.json"]}
  }
}
```

Write `build/draft.in` using explicit references, for example `The unity crossing is [[ota.A.unity_hz|MHz|2]] MHz.` Then run the following command.

```sh
python "$S/paper_values.py" build/paper.json build/prose
```

Repeat the same token in a caption or table row. The output folder contains a separate `draft.txt` and `bindings.json`. The example gives 4.83 MHz at two decimals. Read metrics from `metrics.csv`. Each token specifies the figure ID, record A or B, exact metric key, output unit and decimal count. SI prefixes apply to base V, A, W, F, s and Hz only. Keep the unit in the surrounding prose. The tool substitutes numbers only and rejects mismatched units, unsettled values and nonzero values rounded to zero. It never executes template expressions and cannot discover unmarked numbers elsewhere in the paper.
