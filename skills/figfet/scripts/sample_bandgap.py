"""Recompute the bandgap samples with ngspice. Print to stdout."""

from study_sources import run

MARKERS = (*range(-40, 101, 20), 125)


def simulate(text=None):
    rows = run("bandgap", text)
    if any(len(r) != 8 for r in rows) or [r[0] for r in rows] != list(range(-40, 126)):
        raise ValueError("Expected a complete 1 °C sweep from −40 to +125 °C")
    return rows


def marker_csv(data):
    lines = ["temp_c,veb3_v,ir2_v"]
    for t, _, _, _, e3, ref, _, _ in data:
        if t in MARKERS:
            lines.append(f"{t:g},{e3:.9f},{ref - e3:.9f}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(marker_csv(simulate()), end="")
