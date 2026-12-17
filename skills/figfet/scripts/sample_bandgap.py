"""Recompute the bandgap samples with ngspice. Print to stdout."""

from pathlib import Path
import subprocess
import tempfile

DECK = Path(__file__).with_name("bandgap.cir")
MARKERS = (*range(-40, 101, 20), 125)


def simulate():
    with tempfile.TemporaryDirectory() as work:
        result = subprocess.run(
            ["ngspice", "-n", "-b", str(DECK)],
            cwd=work,
            capture_output=True,
            text=True,
            timeout=30,
        )
        path = Path(work) / "bandgap.dat"
        if result.returncode or not path.is_file():
            raise RuntimeError(result.stdout + result.stderr)
        lines = path.read_text().splitlines()
    rows = [tuple(map(float, line.split())) for line in lines[1:]]
    if [r[0] for r in rows] != list(range(-40, 126)) or any(len(r) != 8 for r in rows):
        raise ValueError("Expected a complete 1 °C sweep from −40 to +125 °C")
    return rows


if __name__ == "__main__":
    data = simulate()
    print("temp_c,veb3_v,ir2_v")
    for t, _, _, _, e3, ref, _, _ in data:
        if t in MARKERS:
            print(f"{t:g},{e3:.9f},{ref - e3:.9f}")
