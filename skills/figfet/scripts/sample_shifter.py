"""Regenerate shifter_samples.json with ngspice, independent of the renderer."""

import json
import math
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIGNALS = ("IN", "B", "X", "Y", "OUT")


def crossings(rows, k, threshold):
    """All threshold crossings, linearly interpolated, in ps."""
    result = []
    for a, b in zip(rows, rows[1:]):
        if (a[k] >= threshold) != (b[k] >= threshold):
            result.append(a[0] + (threshold - a[k]) * (b[0] - a[0]) / (b[k] - a[k]))
    return result


def simplify(rows):
    """Compress one voltage trace with <=0.4 mV linear interpolation error."""
    if len(rows) <= 2:
        return rows
    t0, v0 = rows[0]
    t1, v1 = rows[-1]
    m = (v1 - v0) / (t1 - t0)
    err, split = max((abs(v - v0 - m * (t - t0)), i) for i, (t, v) in enumerate(rows[1:-1], 1))
    if err <= 4e-4:
        return [rows[0], rows[-1]]
    return simplify(rows[: split + 1])[:-1] + simplify(rows[split:])


def simulate():
    result = {"delay_ps": [], "waveforms": {}}
    with tempfile.TemporaryDirectory() as td:
        run = subprocess.run(
            ["ngspice", "-n", "-b", str(HERE / "shifter.cir")],
            cwd=td,
            text=True,
            capture_output=True,
            timeout=60,
            check=True,
        )
        if "error" in (run.stdout + run.stderr).lower():
            raise RuntimeError(run.stdout + run.stderr)
        files = sorted(Path(td).glob("trace-*"), key=lambda p: int(p.name.split("-")[1]))
        for file in files:
            load = int(file.name.split("-")[1])
            rows = []
            for row in file.read_text().splitlines():
                t, *v = map(float, row.split())
                if (
                    len(v) != 5
                    or not all(map(math.isfinite, (t, *v)))
                    or (rows and t * 1e12 <= rows[-1][0])
                ):
                    raise ValueError(f"Invalid simulation rows for {load} fF")
                rows.append([t * 1e12, *v])
            times = {}
            for k, name in enumerate(SIGNALS, 1):
                high = 0.9 if name in ("IN", "B") else 1.8
                times[name] = crossings(rows, k, high / 2)
                targets = (0, high, 0) if name in ("IN", "Y", "OUT") else (high, 0, high)
                observed = [min(rows, key=lambda r: abs(r[0] - t))[k] for t in (0, 900, 2000)]
                if len(times[name]) != 2 or any(
                    abs(i - j) > 0.01 for i, j in zip(observed, targets)
                ):
                    raise ValueError(f"Unexpected {name} response for {load} fF")
                if load == 20:
                    result["waveforms"][name] = [
                        [round(t, 5), round(v, 6)]
                        for t, v in simplify([(r[0], r[k]) for r in rows])
                    ]
            result["delay_ps"].append(
                [load, *[round(a - b, 5) for a, b in zip(times["OUT"], times["IN"])]]
            )
            if load == 20:
                result["crossings_ps"] = {
                    key: [round(v, 5) for v in val] for key, val in times.items()
                }
    if len(result["delay_ps"]) != 9 or "crossings_ps" not in result:
        raise ValueError("Load sweep incomplete")
    return result


if __name__ == "__main__":
    data = simulate()
    print(json.dumps(data))
