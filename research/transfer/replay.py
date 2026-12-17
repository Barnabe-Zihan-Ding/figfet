"""Independent folded-cascode transfer probe. Standard library and ngspice only."""

import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

PIN = "83cbb84d15ab2c13b44ded3c0ab6551890c2362f7b4869bad291c48320862730"
NODES = "inp inn vdd tail xl xr left out yl yr bp bpc bn".split()
COMMANDS = """.temp 27
.control
set numdgt=12
set wr_singlescale
op
wrdata op.dat {nodes} vdd#branch
ac dec 80 1 1G
let gd = db(v(out))
let phase = cph(v(out))*180/pi
let decade = log10(frequency / 1e7)
meas ac cross_log find decade when gd=0 fall=1
wrdata ac.dat gd phase
quit
.endc
.end
"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def operating_point(source, values):
    """DC KCL from the square law and node voltages, without simulator currents."""
    require(len(values) == len(NODES) + 2, "Incomplete operating point")
    v = dict(zip(NODES, values[1:-1]))
    v["0"] = 0.0
    kcl = defaultdict(float)
    kcl["bpc"] += 30e-6
    kcl["bn"] -= 10e-6
    kcl["vdd"] += 10e-6 + values[-1]
    kcl["0"] -= 30e-6 + values[-1]
    gm = {}
    margins = {}
    for line in source.splitlines():
        if not line.startswith("M"):
            continue
        name, d, g, s, b, model, width, length = line.split()
        require(length == "l=1u", "Unexpected device length")
        w_over_l = float(width[2:-1])
        n = model == "nmod"
        sign = 1 if n else -1
        vds = sign * (v[d] - v[s])
        vsb = sign * (v[s] - v[b])
        vt = (0.52 if n else 0.55) + 0.4 * (math.sqrt(0.7 + vsb) - math.sqrt(0.7))
        overdrive = sign * (v[g] - v[s]) - vt
        margins[name] = min(overdrive, vds - overdrive)
        require(margins[name] > 0.05, f"{name} has insufficient DC margin")
        beta = (155e-6 if n else 65e-6) * w_over_l * (1 + 0.04 * vds)
        current = 0.5 * sign * beta * overdrive**2
        gm[name] = beta * overdrive
        kcl[d] += current
        kcl[s] -= current
    residual = max(map(abs, kcl.values()))
    require(len(gm) == 14 and residual < 2e-9, f"Check node current balance {residual}")
    require(abs(v["left"] - v["out"]) < 1e-5, "Mirror balance")
    return dict(
        output_v=v["out"],
        gm_input_s=gm["M1"],
        supply_a=-values[-1],
        minimum_margin_v=min(margins.values()),
        max_kcl_error_a=residual,
    )


def evaluate(source, load_pf, swapped):
    require(sha(source.encode()) == PIN, "Unexpected deck")
    source = source.replace("CL out 0 2p", f"CL out 0 {load_pf}p")
    if swapped:
        source = source.replace("M1 xl inp", "M1 xl inn").replace(
            "M2 xr inn", "M2 xr inp"
        )
    deck = source.replace(
        ".end\n", COMMANDS.format(nodes=" ".join(f"v({n})" for n in NODES))
    )
    with TemporaryDirectory() as d:
        folder = Path(d)
        (folder / "probe.cir").write_text(deck)
        result = subprocess.run(
            ["ngspice", "-n", "-b", "probe.cir"],
            text=True,
            capture_output=True,
            cwd=d,
            timeout=30,
        )
        require(result.returncode == 0 and "Error" not in result.stderr, result.stderr)
        dc = operating_point(
            source, list(map(float, (folder / "op.dat").read_text().split()))
        )
        data = [
            tuple(map(float, line.split()))
            for line in (folder / "ac.dat").read_text().splitlines()
        ]
    require(
        len(data) == 721 and all(math.isfinite(x) for row in data for x in row),
        "AC export",
    )
    require(all(a[0] < b[0] for a, b in zip(data, data[1:])), "Frequency order")
    # ngspice interpolates the dependent log-frequency vector at 0 dB.
    unity = 1e7 * 10 ** float(
        re.search(r"cross_log\s+=\s+(\S+)", result.stdout).group(1)
    )
    brackets = [(a, b) for a, b in zip(data, data[1:]) if a[1] >= 0 > b[1]]
    require(
        len(brackets) == 1 and brackets[0][0][0] <= unity <= brackets[0][1][0],
        "Crossing",
    )
    estimate = dc["gm_input_s"] / (2 * math.pi * load_pf * 1e-12)
    require(abs(unity / estimate - 1) < 0.10, "Check first-order estimate")
    gain, phase = data[0][1:]
    polarity_ok = abs(phase) < 5
    require(polarity_ok != swapped and 80 < gain < 110, "Input sign check failed")
    metrics = dict(
        deck_sha256=sha(deck.encode()),
        dc=dc,
        low_gain_db=gain,
        low_phase_deg=phase,
        expected_polarity_retained=polarity_ok,
        solver_cross_hz=unity,
        first_order_hz=estimate,
    )
    return data, metrics


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path, help="New or empty directory")
    root = p.parse_args().output
    root.mkdir(exist_ok=True, parents=True)
    require(not any(root.iterdir()), "Choose an empty directory")
    source = Path(__file__).with_name("folded.cir").read_text()
    version = re.search(
        r"ngspice-\d+", subprocess.check_output(["ngspice", "-v"], text=True)
    ).group()
    report = dict(simulator=version, source_sha256=PIN)
    for name, load in [("nominal", 2), ("loaded", 8), ("reversed", 2)]:
        data, metrics = evaluate(source, load, name == "reversed")
        report[name] = metrics
        if name == "nominal":
            original = data
        if name == "reversed":
            difference = max(abs(a[1] - b[1]) for a, b in zip(original, data))
            require(difference < 1e-4, "Unexpected magnitude change")
            metrics["largest_gain_change_db"] = difference
        filename = root / f"{name}.csv"
        with filename.open("w", newline="") as dest:
            w = csv.writer(dest, lineterminator="\n")
            w.writerow(["frequency_hz", "gain_db", "phase_deg"])
            w.writerows(data)
        save(
            root / f"{name}.json",
            dict(
                id=name,
                family="folded",
                analysis="ac",
                csv=filename.name,
                sha256=sha(filename.read_bytes()),
                x="frequency_hz",
                y="gain_db",
                phase_deg="phase_deg",
                source="schematic simulation",
                units=dict(frequency_hz="Hz", gain_db="dB", phase_deg="deg"),
                conditions=dict(
                    positive_source_gate="M2" if name == "reversed" else "M1",
                    supply_v=3.3,
                    temperature_c=27,
                    common_mode_v=1.2,
                    differential_ac_v=1,
                    load_f=load * 1e-12,
                ),
            ),
        )
    ratio = report["nominal"]["solver_cross_hz"] / report["loaded"]["solver_cross_hz"]
    require(3.6 < ratio < 4.4, "Load trend")
    report["unity_frequency_ratio"] = ratio
    save(root / "report.json", report)


if __name__ == "__main__":
    main()
