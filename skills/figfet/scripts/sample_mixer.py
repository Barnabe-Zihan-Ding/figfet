"""Recompute the mixer samples with ngspice. Print to stdout."""

from pathlib import Path
import subprocess
import tempfile
import cmath
import json
import math

DECK = Path(__file__).with_name("mixer.cir")
N = 4000  # 100 ns, excluding the duplicated endpoint at 200 ns.


def tone(samples, k):
    """Coherent one-sided complex peak phasor, interior bins only."""
    return (
        2 / N * sum(v * cmath.exp(-1j * math.tau * k * i / N) for i, v in enumerate(samples[:N]))
    )


def simulate():
    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            ["ngspice", "-n", "-b", str(DECK)], cwd=tmp, capture_output=True, text=True, timeout=60
        )
        data = Path(tmp) / "mixer.dat"
        if result.returncode or not data.exists():
            raise RuntimeError(result.stdout + result.stderr)
        rows = [list(map(float, line.split())) for line in data.read_text().splitlines()[1:]]
    if len(rows) != 2 * N + 1 or any(abs(r[0] - j * 25e-12) > 1e-15 for j, r in enumerate(rows)):
        raise ValueError("Expected a 25 ps grid from 0 to 200 ns")
    return list(zip(*rows[N:]))


def samples(cols):
    _, p, n, lp, ln, on, op, _, _, i3, i4, _, _ = cols
    rf = [1000 * (a - b) for a, b in zip(p, n)]
    out = [1000 * (a - b) for a, b in zip(op, on)]
    bins = [tone(out, k) for k in range(1, 66)]
    return {
        "lop_v": [round(v, 5) for v in lp[:801:4]],
        "lon_v": [round(v, 5) for v in ln[:801:4]],
        "i3_ua": [round(v * 1e6, 4) for v in i3[:801:4]],
        "i4_ua": [round(v * 1e6, 4) for v in i4[:801:4]],
        "vo_mv": [round(v, 4) for v in out],
        "peak_mv": [round(abs(v), 5) for v in bins],
        "phase_rad": [round(cmath.phase(bins[0]), 7)],
        "rf_peak_mv": [round(abs(tone(rf, 11)), 5)],
    }


if __name__ == "__main__":
    print(json.dumps(samples(simulate()), separators=(",", ":")))
