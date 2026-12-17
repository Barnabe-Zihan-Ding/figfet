"""Find admissible views across files before spending time on a layout."""

import argparse
import csv
from itertools import combinations
import json
from pathlib import Path

from evidence import read_table, suggest
from publish import record, comparison

QUESTIONS = {
    "transient": "How does the output respond over the observed interval?",
    "sweep": "How large is the excursion across the supplied range?",
    "spectrum": "Which resolved spur limits the coherent record?",
    "phase_noise": "What does the measured offset band contribute?",
    "ac": "How does the transfer vary with frequency?",
    "power": "Where does conversion efficiency peak over the observed loads?",
    "statistics": "What spread and tails appear among the valid samples?",
    "hysteresis": "What is the dynamic separation of the two thresholds?",
    "period": "What is the first full period at the stated threshold?",
    "undershoot": "How far does the output fall from its initial value?",
    "average": "What is the time average over the record?",
}


def plan(paths, factor=None):
    candidates = []
    ready = []
    diagnostics = []
    for n, path in enumerate(paths, 1):
        path = Path(path)
        try:
            if path.suffix.lower() in (".csv", ".tsv"):
                table, h = read_table(path)
                ideas = suggest(table)
                candidates.append(
                    dict(
                        input=n,
                        file=path.name,
                        source_sha256=h,
                        columns=list(table),
                        questions=ideas,
                        next="Confirm column units, reference, source and conditions."
                        if ideas
                        else "Map the independent variable, response, units and analysis explicitly.",
                    )
                )
                continue
            r = record(path)
            mode = r.config["analysis"]
            q = QUESTIONS[r.config.get("event") or mode]
            if "band_1_variance_pct" in r.metrics:
                q = "Which offset band contributes most to random jitter variance?"
            if "settling_s" in r.metrics:
                q = "Does the output settle and remain in band through the readout?"
            candidates.append(
                dict(
                    input=n,
                    file=path.name,
                    source_sha256=r.digest,
                    question=q,
                    views=[p.ylabel for p in r.panels],
                    withheld=r.withheld,
                )
            )
            ready.append((n, r))
        except (ValueError, TypeError, KeyError, OSError, csv.Error) as e:
            diagnostics.append(dict(input=n, file=path.name, error=str(e)))
    pairs = []
    exclude = []
    for (i, a), (j, b) in combinations(ready, 2):
        left = a.config.get("conditions", {})
        right = b.config.get("conditions", {})
        changes = sorted(
            k for k in set(left) | set(right) if left.get(k) != right.get(k)
        )
        try:
            which = factor or (changes[0] if len(changes) == 1 else None)
            comparison([a, b], which)
            pairs.append(
                dict(
                    inputs=[i, j],
                    factor=which,
                    values=[left[which], right[which]],
                    views=[p.ylabel for p in a.panels],
                )
            )
        except ValueError as err:
            exclude.append(dict(inputs=[i, j], changed=changes, reason=str(err)))
    return dict(
        inputs=candidates,
        matched=pairs,
        separate=exclude,
        unreadable=diagnostics,
        next=(
            "Review the matched views and label the changed condition."
            if pairs
            else "Request a matched run or report the available absolute results."
            if factor
            else "Check the proposed question and missing evidence before plotting."
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path, nargs="+")
    p.add_argument("--factor")
    args = p.parse_args()
    result = plan(args.inputs, args.factor)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(bool(result["unreadable"])))
