# Review a circuit revision and related views

Use [netlist import](netlist.md) to capture a projection from each source revision. Keep both JSON files and both original netlists. If reviewing a schematic, include the generated drawing map in each projection. This check reads metadata. Run `netlist.py --verify` separately on the actual slide to detect native edits.

## Compare revisions

```sh
S=skills/figfet/scripts
python "$S/netlist.py" v1.cir review/v1.json --draw review/v1.pptx
python "$S/netlist.py" v2.cir review/v2.json --draw review/v2.pptx
python "$S/circuit_review.py" review/v1.json review/v2.json \
  --sources v1.cir v2.cir --result settling --result spectrum > review/diff.json
```

For a revision which no longer matches the old topology, import the new graph without `--draw` first. A changed terminal or polarity may explain why the layout no longer applies. Keep the resulting review JSON even when the exit status is nonzero.

- Status 0 means no difference requiring review within the reported scope. Status 1 indicates pending review. Status 2 signals an invalid invocation or incompatible projections.
- `terminal_changes` reports old and new connections for matched terminals, including G and B. The old value is translated into the new node namespace for comparison. `model_changes` flags a new device type or model. `parameter_changes` gives the old and new cards when their remaining fields change. Compare these fields as text. Expressions, model values and alternative unit spellings require manual interpretation.
- `source_cells` and `changed_cards` also cover declarations hidden by closed subcircuits. The empty cell key denotes the top level. Unresolved wrappers, unsupported directives or an inconsistent pin projection require review. The report can contain sensitive circuit text.
- `label_changes` tracks shared device and signal labels. Review sign changes, aliases and local names against the manuscript. Labels or geometry alone do not invalidate simulated samples. A pure drawing change can still block delivery of that figure.
- `results_stale` means withhold dependent claims until reconciled or recomputed. Pass `--result` once for every downstream analysis, figure or table identifier. The report flags **all** supplied dependents when the source changes materially or cannot be verified. It does not discover dependencies, run simulations, rewrite a manuscript or delete files. A true stale flag is actionable even when no result IDs were supplied.

For example, the track-and-hold test changes the positive branch load `CLp` from 3 to 5 pF. The original artwork shows the capacitor name alone, so the two geometry maps are identical. The changed component card still invalidates the dependent results.

The optional `--sources` pair must match the hashes of both imports. Only a permutation of complete, single-line device cards within unchanged cell boundaries qualifies as `order_only`. This is a structural check. An order-sensitive simulator or control script may still require a replay. Without both source files, a changed hash remains unresolved even if every displayed value agrees. This protects against hidden changes such as a model parameter or an unparsed directive.

## Link a full figure and a detail

Given a parent containing `X1` of cell `amp`, compare its expanded devices with the local cell scope. If a hierarchy has several levels, pass `--expand` for each ancestor first and use the complete path for `--detail`.

```sh
python "$S/netlist.py" design.cir review/full.json --expand X1
python "$S/netlist.py" design.cir review/detail.json --cell amp
python "$S/circuit_review.py" review/full.json review/detail.json --detail X1
```

The checker maps full-view actual nets to formal ports, removes the selected instance prefix on internal nodes and checks shared local IDs. Ambiguous formal aliases require a separate instance-level review. For a deliberate rename supply `--links links.json` with explicit, one-to-one full-view keys and destination IDs. An example mapping follows.

```json
{"instances":{"X1/M1":"M11"},"nets":{"X1/mid":"stage"}}
```

Identity links are review aids. They cannot certify a split, a merged device or a changed source. Inspect every removed and added ID before updating the device dictionary. A repeated label in unrelated hierarchy scopes does not establish electrical equivalence. This comparison assumes trusted exports from the same importer. It does not establish circuit functionality or verify the behavior of a collapsed implementation.
