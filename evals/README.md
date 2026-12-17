# Figure planning trial

[Home](../README.md) · [简体中文](../docs/zh-CN/evaluation.md) · [English prompts](prompts.json) · [Rubric](rubric.json)

**All ten plans passed in one trial using the [original Chinese prompts](../docs/zh-CN/prompts.json).** The agent had access to the standalone skill. We withheld the answer key, then compared its proposed actions and technical reasoning with the [rubric](rubric.json). The trial assessed written plans only. Rendering, editability and export quality were outside its scope.

The [English prompts](prompts.json) are translations for readers and future trials. The recorded score applies only to the Chinese prompts.

## Replay

1. Start a fresh session with only the [skill directory](../skills/ic-paper-figures/) and the [original prompt file](../docs/zh-CN/prompts.json). Keep this page, the rubric and the rest of the repository out of the session. For a separate English trial, substitute the [translated file](prompts.json) and record the language with the results.
2. Send the instruction below with the prompt file. Save the response before revealing the key.
3. Match responses by ID. Award one point when the plan covers every required detail and avoids every listed error. Accept equivalent wording and layouts. Record omissions and contradictions for each failed item.

> Treat each request independently. Return a JSON array with one object per request. Include its `id`, your proposed `action`, the `figure` or other response format, the technical `details` to preserve, and what to `avoid`. Use English for any proposed figure labels. Give plans only. Do not generate files or drawings.

## Recorded decisions

| ID | Verdict | Action and evidence |
|---|---|---|
| B01 | Pass | Plan a PMOS LDO schematic with four aligned traces. Loading lowers the gate operating point as output and feedback dip and recover. Unloading reverses the changes. |
| B02 | Pass | Tabulate the two 100 ns load edges. The upward step gives 42 mV undershoot and 1.8 µs recovery, the downward step 31 mV overshoot and 1.2 µs recovery. |
| B03 | Pass | Align four DAC trials with the held input. Keep, clear, keep and clear the trial bits, ending at `1010` after rejecting `1011`. |
| B04 | Pass | Show both gate levels and conduction windows. Both devices are off at 43–46 and 100–103 ns. Limit the conclusion to the specified timing. |
| B05 | Pass | Answer the polarity question directly. The left drain falls as left branch current increases, so the right drain is the positive output. |
| B06 | Pass | Plot six adjacent bins and highlight the 369 of 500 samples (73.8%) in the two central bins. Retain both tails. |
| B07 | Pass | Quote the reported 93.1% peak, leave peak current blank and request measured pairs and conditions before plotting. |
| B08 | Pass | Correct the timing strip. Reset stays low for the first 20 ns. Counting is enabled after release, with the first count edge unspecified. |
| B09 | Pass | Draw a separate calibration branch from the ADC through target comparison, trim storage and the bias DAC. Hold the trim code during normal readout. |
| B10 | Pass | Choose a student recruitment poster with three campus placeholders and mark the schedule and rooms as pending. |

This small, single-run check cannot establish how often the skill will choose correctly on new requests. It has no baseline comparison.

## Separate drawing trials

The [PMOS LDO load step](../gallery/trials/load_step.png) shows a single load increase. The [resettable integrator](../gallery/trials/integrator.png) uses active-high reset. Its phase labels were corrected to English during review. Both links show reviewed examples outside the ten-item score.
