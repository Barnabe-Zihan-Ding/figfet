# From a description to a drawing

The agent reads the request in context. Use this guide when the author describes a phenomenon, says “画个主图”, or asks which figure would help. They need not know the name of any example. The Python scripts implement editable geometry and analytical examples. They do not parse prose.

## Decide what the reader should see

Identify the **subject**, the **event or comparison**, and **what must be visible**. Read exclusions and corrections before picking a layout. A request for “只画负载跳大的情况” specifies an edge. “只在输出和栅极画小波形” restricts the annotations, leaving the rest of the circuit electrically intact. “不想画整张曲线” still allows a local sketch if the author asks for one. Retain the last agreed constraints unless superseded.

- **Where is the contribution?** One overview or a transistor implementation. Preserve the full causal path through the new part. Use a local inset for a duplicated internal cell. Prefer separate views if the authors are comparing two implementations.
- **What happens when …?** Put the stimulus and response at the affected nodes of one circuit. Show a short path and local traces. Use matched circuit snapshots if the switch connectivity changes. Use stacked timing if the order of events is itself the claim.
- **How much, how fast, under what conditions?** Select a quantitative plot with units, source values and the defining threshold. For an overview plus an accurate number, use the main circuit with a separate aligned plot. A miniature waveform cannot substitute for a calibrated plot.
- **Why is one case better?** Hold unrelated geometry and axes fixed. Highlight only the causal difference. A marked failure needs a defined criterion. Compare the results under matching conditions.
- **What is missing from this paper?** Map each unsupported claim to the least complicated evidence that would resolve it. Skip material already readable in the existing figures. If the user asks only for advice, return the proposed figures and reasons without changing files.

Use the nearest starting point from the table. Combine or redraw as needed. None of the example diagrams identifies an unspecified user's design. A new charge pump, PLL, bandgap or switched network can use the shared symbols and plot helpers without a dedicated template.

| What the author means | Best starting point | Keep visible |
|---|---|---|
| “LDO 负载一上去，栅极怎么动才把输出拉回来” | `ldo_nodes` | Load event, sensed droop, correct amplifier input, gate action, pass current and recovery |
| “只要稳压器结构图，别加小波形” | `ldo_nodes --nodes none` | Pass device, sense tap, reference, EA and output. Drop path arrows with `--no-flow` when requested |
| “解释 LDO 阶跃响应的解析式” | `ldo` | Regulator plus normalized response with explicit assumptions |
| “加载卸载各跌了多少，几微秒进带” | `settling` | Shared axes, old/new levels, edge duration and final entry. Use actual data for device results |
| “关开关那一瞬间保持端怎么跳了” | `charge` | Hold node, injection and coupling terms. For continuous acquisition use `sampler` instead |
| “哪个节点先掉，正反馈怎么翻” | `comparator` | Preset state, competing discharge paths, node names and regeneration. A different latch needs different connectivity |
| “二分试哪一位，什么时候锁存” | `sar` | Trial, comparison, update, end condition and one consistent sample |
| “残差如何交给下一级” | `pipeline` or `mdac` | Choose architecture for stage alignment, local phase views for reference selection and charge transfer |
| “驱动两边怎样共用反馈” | `amplifier` | Actual output sensing, control polarity and actuator. Trace the physical loop before simplifying |
| “补偿电容怎么分裂两极点” | `ota` | Match Miller endpoints to the model and compare the correct gain quantity |
| “两相相加后失调去哪了” | `chopper` | Both polarities and the duration-weighted residual |
| “画一下两路闭环往哪走” | `filter` | Direction overlays alongside each physical feedback branch |
| “换相会不会共通，死区谁续流” | `interlock` | True conduction interval and device orientation. For two ideal current slopes use `buck` |
| “上电以后截几拍看看周期” | `scope` | Same records, explicit zoom window and channel labels |
| “角落和失配分开看” | `variation` | Process, temperature, histogram count, tails and actual units |
| “不同电流和电容组合能否赶上时限” | `design_map` | Surface and numerical slices with the same model and limit |
| “SNDR 随输入频率变多少” | `performance` | Only requested spectrum, sweep or static panels. Do not add unrelated panels for symmetry |
| “哪个模块最耗电” | `budget` | Components at the same operating point. Omit area if absent |
| “轻载省在哪里” | `losses` | Matched operating points, signed difference and loss contributions |
| “截面和寄生怎么对应” | `section` | Terminal polarity, material regions and linked equivalent |
| “这两组单元怎么放” | `matching` | Unit coordinates, dummies and geometric relation |

## Draw small waveforms that mean something

Use `node_wave.pulse` for the node response the author wants the reader to notice. A local waveform is a path in its own group. It is not a wired branch. Keep a gap from the conductor and use the same label and color as the actual node. Reserve space near the net before routing the rest of the circuit. Avoid decorative axes, duplicate labels or an extra panel unless the time or amplitude scale matters.

1. Distinguish a sustained change of operating point from a finite pulse. The input may step, the output may dip and recover, and a control node may settle at a different voltage. Never stamp identical square pulses onto all three. Anchor all traces to one event. Preserve both samples at an abrupt edge and the actual delay before a response.
2. Follow the loop in the user's topology. With direct PMOS gate drive and a rising load, VOUT and VFB dip, VG falls and IP increases. On release the changes reverse. A directly driven NMOS requires VG to rise to source more current. Check headroom, extra inverters, feedforward or a flipped pass-device orientation before transferring this example. A rising/falling signal-flow arrow in the schematic indicates causality, not voltage polarity.
3. If numbers or real waveforms are requested, locate the source, units and probe names. With no records offer a clearly qualitative sketch or specify the missing columns. Keep unknown values out of the figure. If a baseline topology is unspecified in an illustrative request, choose a conventional example, state it and continue. For an exact redraw, ask only for necessary unresolved inputs.
4. Interpret one-column as a physical constraint. Recompose rather than scale an entire double-column figure. Inspect a small preview and verify that no callout appears electrically connected. If the request names specific nodes, inspect the saved **Trace /** groups and check the rendered output against the requested subset.

### Editable LDO example

```sh
python3 scripts/studio.py build --only ldo_nodes --event apply --device pmos --nodes iload vg vout --single
python3 scripts/check_wiring.py build/ldo_nodes.json
python3 scripts/inspect_pptx.py build/ldo_nodes.pptx --native --clean --width-mm 88.9
python3 scripts/render.py --check --proof-px 600 build/ldo_nodes.pptx
```

Use `apply` for a load increase, `release` for a decrease, and `pulse` for both edges. Valid trace names are `iload`, `vout`, `vfb`, `vg` and `ip`. `--device nmos` moves the source to the output and swaps the amplifier inputs. Assume sufficient available gate drive. The model ignores the incremental divider current and uses normalized time, capacitance and transconductance. For a unit load increase and u ≥ 0, ΔVOUT = −u exp(−u), ΔIP = 1 + (u − 1) exp(−u). The derivative of the voltage equals ΔIP − ΔILOAD. Negative steps use reversed signs. These are qualitative small-signal envelopes, not measured performance.

### Reuse at another node

```python
from node_wave import pulse
from symbols import BLUE, canvas, finish_deck, label, sub

prs, g = canvas(48, width=96)
pulse(g, 11, 8, 74, 17, [(0, 1), (2, 1), (2, 0), (6, 0)], BLUE, "reset",
      guides=(2,), baseline=0, window=(0, 6), limits=(0, 1))
label(g, 48, 36, sub("V", "RST"), BLUE)
finish_deck(prs).save("reset.pptx")
```

For a real trace, supply the original time/value pairs. Use the same `window` for timing comparisons and same `limits` for magnitude comparisons. Independent autoscaling suits qualitative direction only. Guides and baselines use the original units. Check for clipped events, top/bottom inversion, missing samples or too many traces competing for one space. Do not relabel normalized examples as the user's data.


## Compare layouts

Use the user's language in the conversation. Translate every in-figure phrase into English, including review headings, insets, legends and footnotes. Use short technical terms such as **Reset**, **Integrate**, **Load increase** and **Load release**. Retain the author's variable, sign, clock and unit conventions. Do not paste the request into the artwork.

For “多给几版我挑一下”, keep content fixed and decide which aspect of the presentation merits comparison. If an inline pulse, exact panel order or other placement is mandatory, preserve it in **all** candidates. Organize the remaining space in different ways. Offer a single version for a direct correction or a selected layout.

```sh
python3 scripts/studio.py build/loop --only ldo_nodes --variants --render
python3 scripts/studio.py build/adc --only performance --variants --render
```

- The LDO preset compares local node traces, a shared time base and a circuit over a signal sequence. Combine it with `--event apply --nodes iload vg vout --single` for a three-trace single-column review. For this preset at least one trace is required.
- The ADC preset shows the same synthetic samples as four balanced panels, a wide spectrum, or two full-width linearity plots. Check the new panel letters before citing a panel in the manuscript.
- For other requests, **compose the alternatives** from a shared circuit or data source. Use `from options import save_options` and `save_options("build/custom", "loop", [("Local detail", a), ("Timing first", b)], proofs=True)` for single-slide Presentation objects. With existing drawings use `python3 scripts/options.py build/custom Local_detail.pptx Timing_first.pptx --render`. Supply short English stems or use the Python API for custom titles. No automatic layout changes are made by the combining tool.
- Use a fresh folder, two to eight shape-only decks from this toolkit at the same width and editing scale, with no notes, links or embedded items. Break unusually tall sets into batches. The output contains individual native drawings, a vertically stacked `compare.pptx` and `options.json`. With rendering enabled, each drawing and the review sheet also has a PDF plus large and small PNGs.
- Inspect **each** candidate, not just the sheet. Verify all text in English, the same mandatory nets and samples across versions, clearance around the new labels and the actual print width. Share the stacked preview, point out the strongest version for this paper's claim and link the individual files. Keep the original A/B/C options available after selection.
