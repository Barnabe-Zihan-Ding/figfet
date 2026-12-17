# From structural netlist to reviewed schematic

Use this path to recover the actual terminal order before choosing a publication view. A topology match proposes geometry. Independently review polarity, clocks, feedback and what the paper leaves implicit. Keep the source, projection JSON and editable master together.

## Try an imported circuit

With the repository and its Python requirements installed, run these commands from the checkout. Installed skills accept a user-provided netlist in place of the research file.

```sh
S=skills/figfet/scripts
python "$S/netlist.py" research/circuits/sha.cir build/track.json --draw build/track.pptx
python "$S/render.py" --check --proof-px 880 build/track.pptx
python "$S/print_audit.py" build/track.pptx --width-mm 177.8 --pdf build/track.pdf --strict
python "$S/netlist.py" research/circuits/sha.cir build/review.json --verify build/track.pptx
```

The SHA example is a differential track-and-hold with unity-gain buffers. Follow each load back to the corresponding inverting input. The two star symbols each stand for one parallel NMOS and PMOS. `drawing.transmission_gates` records the original four terminals for each data pair and the two separate gate assignments. Check the timing of the two drive signals against the stimulus separately.

For every user file start with import alone. Inspect `instances`, `opaque`, `unresolved_directives`, `ignored` and `boundaries` before drawing. Choose a cell or expand selected instance paths. Keep unexpanded, declared subcircuits as separate blocks with distinct pins. Each expansion lists formal-to-actual ports, namespaces local nets and preserves ground `0`. Explicitly open the parent before its child. These commands illustrate the paths for a design named `front.cir` with subcircuit `amp` and nested instances `X1/X2`.

```sh
python "$S/netlist.py" front.cir build/top.json
python "$S/netlist.py" front.cir build/amp.json --cell amp
python "$S/netlist.py" front.cir build/expanded.json --expand X1 --expand X1/X2
python "$S/netlist.py" core.scs build/spectre.json --dialect spectre
```

Only use writable destinations intended for this build. A rerun overwrites the requested JSON and any requested new PPTX. The JSON contains original circuit information. Keep it subject to the same restrictions as the source.

## Scope of import

| Syntax | Treatment |
|---|---|
| SPICE | Use `*` for the title and comments. The first non-comment line is a card. Instance IDs become uppercase, nets and models lowercase. Use plain ordered nodes, `+` continuations, simple positional cell ports and `key=value` parameters. |
| Spectre subset | Case-sensitive `instance (node1 node2 ...) master key=value`, `subckt` and `ends`, explicit primitive masters or supported model names. Backslash continuations are accepted. Real PDK wrappers need separately confirmed definitions. |
| Primitive terminals | MOS in D G S B order with known nmos or pmos model, three-terminal NPN or PNP in C B E order, R C L, V I and declared cells. A SPICE M card retains MOS terminal order even if its polarity is unknown. An unknown X or Spectre wrapper only has numbered nodes. |
| Nonstructural cards | Keep source line numbers and source hash. No parameter arithmetic, model fitting, inherited parameter resolution, file inclusion or simulator execution. Ignore control blocks. Unknown directives such as includes and conditionals block drawing. |
| Unresolved devices | The graph may have opaque entries. Unknown direct SPICE card types retain their raw card without guessed pins. Resolve the model or provide a trusted structural excerpt before drawing. A declared, closed cell exposes its boundary only. Examine its definition separately. |

Use simple node identifiers. Slash separates nested instances and `@` introduces generated ports. Check the original source for unsupported bus, escaped name, global net, bulk, local model or conditional syntax. Avoid treating a many-finger layout extraction as a compact schematic. Obtain a verified instance map before combining devices.

## When automatic placement applies

The matcher uses device kinds and a bijective correspondence of terminal connections, with `0` as the reference. Extra or missing core devices stop the match. Reordering cards or changing MOS IDs retains the topology. Stimulus voltage sources must go from the expected external nets to ground. Their names are recorded in `drawing.omitted_sources`. Review the mapping if editorial names for ports differ from source names.

| Layout | Matching scope | Print width |
|---|---|---|
| Five-transistor OTA | NMOS pair and tail, PMOS diode and mirror load | 88.9 mm |
| `ota.cir` | Two stages, PMOS output, Miller and load capacitors, shared diode-connected NMOS bias | 88.9 mm |
| `ring.cir` | Three or five CMOS inverter stages, one shunt capacitor per stage | 88.9 or 177.8 mm |
| `ldo.cir` | Differential error amplifier, PMOS pass device, divider, ESR and load capacitor, literal zero-volt current probe before the load | 177.8 mm |
| `sha.cir` | Two complementary switches, hold capacitors and mirror-biased two-stage followers. Requires the names `inp`, `inm`, `track` and `hold` to fix sign and control identity | 177.8 mm |

Inspect at print width and enlarged. For long IDs or a different manuscript vocabulary, copy the `drawing.view` object into a new JSON file, adjust `names`, `labels` and `offsets` and supply it through `--map`. Keep unique public identifiers and record how they map back. Plan another layout for a circuit outside the matched families.

## Write an explicit view

For a series resistor `R1 in out 1k` and shunt capacitor `C1 out 0 1p`, save this as `rc-view.json` and use `python "$S/netlist.py" rc.cir build/rc.json --map rc-view.json --draw build/rc.pptx`.

```json
{
  "size": [252, 100],
  "devices": {"R1": [90, 25, "h"], "C1": [160, 57, "v"]},
  "ports": [["in", 40, 25, 0, -10], ["out", 212, 25, 0, -10]],
  "grounds": [[160, 80]],
  "labels": {"in": "V_IN", "out": "V_O"},
  "highlight": ["out"],
  "routes": [
    [[40, 25], "R1.A"],
    ["R1.B", [212, 25]],
    [[160, 25], "C1.A"],
    ["C1.B", [160, 80]]
  ]
}
```

- Use integer print points and a downward y axis. Size is width then height. MOS poses are `[x,y,gateSide]` with −1 for left or 1 for right. V and I use `[x,y]` with P above N and downward current. BJT poses use `[x,y]`. Passive poses add `h` or `v`, optionally prefixed with a minus to swap A and B. L supports only horizontal placement. The first terminal is A.
- A declared cell takes `[left,top,width,height,["in","ref"],["out"]]`. Assign every formal once. The left and right lists order pins from top to bottom in evenly spaced slots. Use `X1:in` to name a cell anchor, `M1.G` for a primitive. Provide room for the center name and the two columns of formal names. No connection across the box is assumed.
- `rails` takes `[net,xLeft,xRight,y]` per supply. Extend the bar 5 pt outside the outer taps. `ports` takes `[net,x,y,labelDx,labelDy]`. `grounds` uses `[x,y]` on net `0`. Optional `tags` gives `[net,x,y]` for free labels. Check these locations by eye. A tag cannot replace a terminal.
- `highlight` lists nets for a blue path. Add `contrast` for an opposing red path. Use distinct signal names, keeping supplies and ground black. Associated ports, junctions and labels inherit the assigned ink. Use [the circuit proof](redraw.md) to verify the result.
- `routes` lists orthogonal polylines using device anchors and coordinates. A tee needs an endpoint on the other segment. A junction is added automatically where the branches meet. Two through-lines crossing in their interiors stay disconnected. Keep conductors off device bodies. Split distant islands only at corresponding named ports, grounds or supplies.
- `names` maps visible instance IDs to short display names. `labels` maps nets to text. The first underscore begins a true subscript. `offsets` gives a label displacement pair for each selected primitive. `omit` permits named V or I test sources only. Their visible interfaces must remain exposed. Never remove a functional source to simplify routing.

## What the check establishes

The importer constructs each device's expected nets from its physical card. The drawing audit checks the geometric conductor islands against those nets and explicit aliases. `drawing.logical` contains source net IDs. `drawing.expected` separates physical islands for the wire checker. `drawing.body_ties` retains implicit MOS bodies. Review unusual ties manually.

The CLI reopens the generated PowerPoint, checks supported conductors, junctions, MOS anchors, gate extensions and symbol geometry, then exports. `--verify` regenerates a comparison deck from the given circuit and view. Any native edit or electrical mismatch needs review. Other anchors such as capacitor plates and TG edges use the original map and graphic comparison. Hidden parameters, functional behavior, correctness of a chosen abstraction, physical clearances and source authenticity require separate review. A clean comparison does not detect parameter changes that leave the visible figure identical. Preserve hashes of the source and the approved revision.
