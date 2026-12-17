"""Recompute the mixer samples with ngspice. Print to stdout."""

import cmath
import json
import math

from study_sources import check_value, configured, run

N = 4000  # 100 ns, excluding the duplicated endpoint at 200 ns.
RF_MHZ = 110
BIN_MHZ = 10


def tone(samples, k):
    """Coherent one-sided complex peak phasor, interior bins only."""
    return (
        2 / N * sum(v * cmath.exp(-1j * math.tau * k * i / N) for i, v in enumerate(samples[:N]))
    )


def simulate(text=None):
    rows = run("mixer", text)
    if len(rows) != 2 * N + 1 or any(
        len(r) != 13 or abs(r[0] - j * 25e-12) > 1e-15 for j, r in enumerate(rows)
    ):
        raise ValueError("Expected a 25 ps grid from 0 to 200 ns")
    return list(zip(*rows[N:]))


def samples(cols, lo_mhz=None):
    if lo_mhz is None:
        lo_mhz = configured("mixer")[1]
    check_value("mixer", lo_mhz)
    lo_mhz = int(lo_mhz)
    _, p, n, lp, ln, on, op, _, _, i3, i4, _, _ = cols
    rf = [1000 * (a - b) for a, b in zip(p, n)]
    out = [1000 * (a - b) for a, b in zip(op, on)]
    bins = [tone(out, k) for k in range(1, 66)]
    target = (RF_MHZ - lo_mhz) // BIN_MHZ

    # Exactly two cycles, leaving all DFT calculations on the unthinned grid.
    # Interpolate only the steering panel when its display grid falls between samples.
    def window(values, factor=1.0, digits=5):
        result = []
        for j in range(201):
            i, rem = divmod(400 * j, lo_mhz)
            v = values[i] + rem * (values[i + 1] - values[i]) / lo_mhz
            result.append(round(factor * v, digits))
        return result

    data = {
        "lop_v": window(lp),
        "lon_v": window(ln),
        "i3_ua": window(i3, 1e6, 4),
        "i4_ua": window(i4, 1e6, 4),
        "vo_mv": [round(v, 4) for v in out],
        "peak_mv": [round(abs(v), 5) for v in bins],
        "phase_rad": [round(cmath.phase(bins[target - 1]), 7)],
        "rf_peak_mv": [round(abs(tone(rf, RF_MHZ // BIN_MHZ)), 5)],
    }
    # The historical v2.2 sample schema represents the 100 MHz operating point.
    if lo_mhz != 100:
        data["lo_mhz"] = [lo_mhz]
    return data


if __name__ == "__main__":
    print(json.dumps(samples(simulate()), separators=(",", ":")))
