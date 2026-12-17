"""Cross-check six physical trends and compare two sample densities for each circuit."""

import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from run import case, require, simulator_version


# Independent of the figure generator. Preserve all paired results, including failures.
# The transient grids differ by 2x. Allow two standard intervals for threshold delay.
# For other metrics use conservative relative tolerances for these particular decks.
KEYS = {
    "sha": ("settling_s", 1e-9, 0, 1),
    "ldo": ("undershoot_v", 0, 0.02, 1),
    "ota": ("unity_hz", 0, 0.002, -1),
    "ring": ("period_s", 0, 0.005, 1),
    "schmitt": ("hyst_v", 0, 0.01, 1),
    "rectifier": ("average_v", 0, 0.002, 1),
}


def validate():
    version = simulator_version()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "id",
            "simulator",
            "metric",
            "standard",
            "refined",
            "abs_difference",
            "abs_limit",
            "trend_ok",
            "within_limit",
        ]
    )
    failed = []
    with TemporaryDirectory() as directory:
        for family, (key, atol, rtol, direction) in KEYS.items():
            previous = None
            for ordinal in range(1, 5):
                standard, refined = (
                    case(family, ordinal, Path(directory), version, refine=refine)[
                        "metrics"
                    ][key]
                    for refine in (False, True)
                )
                name = f"{family}_{ordinal}"
                limit = max(atol, rtol * abs(refined))
                delta = abs(standard - refined)
                trend_ok = previous is None or all(
                    direction * (a - b) > 0
                    for a, b in zip([standard, refined], previous)
                )
                previous = standard, refined
                writer.writerow(
                    [
                        name,
                        version,
                        key,
                        standard,
                        refined,
                        delta,
                        limit,
                        trend_ok,
                        delta <= limit,
                    ]
                )
                if delta > limit or not trend_ok:
                    failed.append(name)
    require(not failed, f"Validation failed for {', '.join(failed)}")


if __name__ == "__main__":
    validate()
