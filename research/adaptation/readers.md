# Reader study plan and blank instrument

**Status** — Proposed external evaluation. No readers have participated. The script creates assignments and empty forms only. The two adaptation cases, gallery, six development circuits and transfer probe are excluded from the external test set.

## Question and comparison

Can a circuit reader recover the correct condition and technical answer more often from a generated figure, and can an author revise it without introducing new errors? Freeze the hypotheses, acceptance tolerances, complete scoring key, stopping rule and analysis script before revealing the held-out inputs. Ask a circuit expert independent of the generator authors to own the sealed key. Check applicable participant consent and institutional review requirements before recruitment.

Use 24 independently sourced designs in six families of four. Keep shared cores, renamed copies and parameter variants in the same design cluster. Replace duplicates before assignment. Record permission to distribute each input. Materialize three requests per design using the prompts below. Fix the physical width, labels, input units, source stage, output format and any underdetermined fields in the task manifest. A second reviewer checks the key and resolves discrepancies before generation.

| Brief | Request given to each method | Reader question | Independent acceptance key |
|---|---|---|---|
| Trace | Draw the circuit for the stated signal path. Collapse secondary circuitry if helpful. | During the specified state, where does the signal return, and does the observed node rise or fall? | Named state, boundary terminal, endpoint, sign and any acceptable aliases from connectivity and a signed perturbation |
| Choose | I have these records. Show the most informative comparison the evidence supports. | Which operating point limits the stated metric, and what is its value? If a comparison is unsupported, what is missing? | Admissible comparisons, paired conditions, numerical answer with units and tolerance, alternative views and specific missing evidence |
| Revise | Replace this operating point. Preserve the approved layout and unrelated edits. | Which quantity changed, what is its new value, and which independent annotation stayed fixed? | Changed condition, recalculated value, immutable labels or groups, permitted movement and conflicts requiring review |

Include missing or mismatched controls in the choice tasks. For trace tasks define a real state and a perturbation suitable for the held-out circuit. Do not infer a signal direction from connectivity alone. The editor subtask follows only after the reader answer has been locked. Ask the reader to move a specified callout into a marked empty area and update a specified annotation from a supplied fact, preserving all unrelated circuitry and values.

Use the same model snapshot, tool environment, user prompt, allowed source files, token and time budgets, random-seed policy and maximum repairs. Compare direct prompting, the same prompt plus the printed style guide, the frozen v2.2.0 skill and the complete candidate. Save all outputs and failure logs. If a tool cannot handle a task, flag it before analysis. Count a missing required artifact as a generation failure. A justified refusal on an unsupported claim requires the predeclared explanation. Keep diagram-only baselines in a separate common-task analysis.

## Allocation and masking

Run the following example privately. Choose and record a new undisclosed seed for the actual trial. The example value only tests the instrument.

```sh
python research/adaptation/allocate.py build/blank-forms --seed 49173 --blocks 1
```

Assign the held-out designs to F1D1 through F6D4 before running the allocation. Each block has 12 reader slots. Each reader sees all 24 designs once, in randomized order, with two examples of each method and brief combination. Within a block each of the 72 design–brief pairs is evaluated once per method, by different readers. A block has 288 assignments. This count follows the balancing constraint and does not imply statistical power. Use a separate feasibility pilot to estimate variance, reader fatigue and time limits. Set the number of complete blocks before the formal study. A second block permits independent repeated ratings of each artifact.

An independent coordinator keeps `private-key.csv` and the seed away from readers and scorers. Assign qualified readers to randomized reader codes. Attach each anonymous token to a stimulus and the corresponding question. Strip version names, author metadata, branding and file paths from exposure copies while preserving the figure. Present at the final inclusion width with the same renderer and viewing conditions. Use identical display and zoom rules, randomized breaks and neutral practice tasks. Record whether a participant recognizes a method. Visual style may reveal identity despite masking. Limit each person to their own reader sheet and stimuli.

## Scoring form

- Record the relevant condition, technical answer, units and supporting visible mark in free text before revealing the key. A missing-evidence response must identify the missing condition. Time from display to locked answer in seconds.
- Rate readability from 1 (unreadable at publication size), through 3 (requires effort), to 5 (readable immediately). Rate visual order separately from 1 (ambiguous hierarchy), through 3 (usable after searching), to 5 (clear hierarchy and aligned references). Allow all five integer ratings.
- Start a separate editor timer on opening the native file. Stop on first submitted revision. Save it for independent validation. Use edit status `submitted`, `timeout`, `missing_native` or `withdrawn`. Keep reasons and durations for failed attempts. Never encode an unavailable time as zero.
- Two masked assessors score the condition and technical answer, adjudicate disagreements and inspect edits against the source. Keep initial judgments for agreement reporting. The allocation key stays sealed until scores are locked.

The primary endpoint is the proportion of assigned tasks with a valid output **and** a correct condition and technical answer, including units or the specific predeclared evidence gap. Report generation coverage, unsupported claims, correctness conditional on output, successful revision fraction, time, readability and visual order separately. Report withdrawals and missing responses with their reasons and a prespecified sensitivity analysis. Compare the full and frozen methods first. Report paired design effects and uncertainty accounting for repeated readers and designs, for example with crossed random effects for design and reader. Use the other arms as secondary contrasts. Treat repeated ratings, operating points and task variants as dependent observations. Release only deidentified records with permission.
