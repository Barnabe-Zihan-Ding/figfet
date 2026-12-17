"""Run the six fixed FigFET circuits and export 24 traces. No third-party Python packages."""

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent
# Prevent a replacement, edited or user-supplied netlist from executing commands.
DECKS = {
    "sha": "9681764c9aaf7f2a1b9e3c94f004908fa79d090a36759d9f779f85b19f99b678",
    "ldo": "8c0832cf165b3379a36bcf8c0510f622cc0f793e1377a2f7eab2c6a7e26b95ee",
    "ota": "7af4ea9642baf4831e80f06726931fdea2c0098f5e8773c14c5fc8a52793ad8c",
    "ring": "b485810a0970c053a0d28483aad89a7ad7f2b0ddd8e8fe0a2692dc1e66c147c8",
    "schmitt": "4da7dc4b075595e8e282fcbf3a461c1e0c8f7e055d60f6b7872994051efb9543",
    "rectifier": "f2899e310f184771618c63679bde61997e7e3589f76277e7a5859c80c3c08d93",
}
# Literal substitutions in the fixed sources. Change just one control per sweep.
SWEEPS = {
    "sha": ("load_f", (1, 3, 5, 8), 1e-12, "0 3p", "0 {}p", 2),
    "ldo": ("high_a", (5, 10, 15, 20), 1e-3, "1m 10m", "1m {}m", 1),
    "ota": ("load_f", (1, 3, 5, 8), 1e-12, "0 3p", "0 {}p", 1),
    "ring": ("load_f", (50, 100, 150, 200), 1e-15, "0 100f", "0 {}f", 5),
    "schmitt": ("load_f", (10, 20, 50, 100), 1e-15, "0 20f", "0 {}f", 1),
    "rectifier": ("load_ohm", (2, 5, 10, 20), 1e3, "0 5k", "0 {}k", 1),
}
# Analysis, expected number of exported points (endpoints included), ngspice expressions.
PLANS = {
    "sha": (
        "tran 500p 600n 0 250p",
        1201,
        {
            "vin_v": "v(inp)-v(inm)",
            "vout_v": "v(outp)-v(outn)",
            "vhold_v": "v(hp)-v(hn)",
            "track_v": "v(track)",
        },
    ),
    "ldo": (
        "tran 25n 40u 0 12.5n",
        1601,
        {
            "iload_a": "vload#branch",
            "vout_v": "v(out)",
            "vgate_v": "v(vg)",
            "vfb_v": "v(fb)",
        },
    ),
    "ota": (
        "ac dec 40 10 1G",
        321,
        {"gain_db": "db(v(out))", "phase_deg": "cph(v(out))*180/pi"},
    ),
    "ring": ("tran 10p 30n 10n 5p", 2001, {"vin_v": "v(y5)", "vout_v": "v(y1)"}),
    "schmitt": ("tran 250p 440n 0 100p", 1761, {"vin_v": "v(in)", "vout_v": "v(out)"}),
    "rectifier": (
        "tran 500p 5u 4.6u 250p",
        801,
        {"vin_v": "v(p)-v(n)", "vout_v": "v(out)"},
    ),
}
PROBES = {
    "ota": [
        "let decade = log10(frequency / 1e7)",
        "meas ac logcross find decade when gain_db=0 fall=1",
        "meas ac unity when gain_db=0 fall=1",
    ],
    "ldo": ["meas tran before find vout_v at=1u"],
    "sha": [
        "let outside = (time le 395n) * (abs(vout_v - 0.30) gt 0.001) * time",
        "meas tran endbad max outside",
        "meas tran readout find vout_v at=395n",
    ],
    "schmitt": [
        "meas tran upper find vin_v when vout_v=0.9 fall=1",
        "meas tran lower find vin_v when vout_v=0.9 rise=1",
    ],
    "ring": ["meas tran period trig vout_v val=0.9 rise=1 targ vout_v val=0.9 rise=2"],
    "rectifier": ["meas tran dcvalue avg vout_v from=4.6u to=5u"],
}
CONDITIONS = {
    "ldo": dict(low_a=1e-3, edge_s=4e-7, step_s=5e-6, output_f=1e-6, esr_ohm=1.0),
    "sha": dict(track_end_s=4e-7, hold_f=4e-12, input_step_s=2e-8),
    "ota": dict(common_mode_v=0.9, differential_ac_v=1.0),
    "schmitt": dict(ramp_s=2e-7),
    "rectifier": dict(source_hz=1e7, source_peak_v=1.5, source_ohm=50, output_f=5e-10),
    "ring": dict(stages=5),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(valid, message):
    if not valid:
        raise ValueError(message)


def build(family, ordinal):
    deck = (BASE / (family + ".cir")).read_text(encoding="ascii")
    require(digest(deck.encode()) == DECKS[family], f"Untrusted {family} source")
    name, values, scale, old, new, reps = SWEEPS[family]
    require(deck.count(old) == reps, "Unexpected number of replacements")
    value = values[ordinal - 1]
    deck = deck.replace(old, new.format(value))
    conditions = dict(temperature_c=27, **CONDITIONS[family])
    if family != "rectifier":
        conditions["supply_v"] = 1.8
    conditions[name] = float(f"{value * scale:.8g}")
    analysis, _, expressions = PLANS[family]
    mode = analysis.split()[0]
    x, y = ("frequency_hz", "gain_db") if mode == "ac" else ("time_s", "vout_v")
    commands = [".temp 27", ".control", "set numdgt=12", "set wr_singlescale", analysis]
    if mode == "tran":
        commands.append("linearize")
    commands.extend(f"let {column} = {expr}" for column, expr in expressions.items())
    commands.extend([f"meas {mode} low min {y}", f"meas {mode} high max {y}"])
    commands.extend(PROBES[family])
    commands.extend(
        ["wrdata trace.dat " + " ".join(expressions), "quit", ".endc", ".end", ""]
    )
    return deck.replace(".end\n", "\n".join(commands)), [x, *expressions], y, conditions


def simulate(deck, n, header):
    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "test.cir").write_text(deck, encoding="ascii")
        proc = subprocess.run(
            ["ngspice", "-n", "-b", "test.cir"],
            cwd=directory,
            timeout=60,
            text=True,
            env={**os.environ, "LC_ALL": "C"},
            capture_output=True,
        )
        log = proc.stdout + proc.stderr
        trace = root / "trace.dat"
        if (
            proc.returncode
            or not trace.is_file()
            or re.search(r"error:|aborted|failed!", log, re.I)
        ):
            raise RuntimeError(log)
        checks = {
            k: float(v) for k, v in re.findall(r"^(\w+)\s+=\s+([-+\deE.]+)", log, re.M)
        }
        rows = [
            list(map(float, line.split())) for line in trace.read_text().splitlines()
        ]
    require(len(rows) == n, f"Expected {n} points but found {len(rows)}")
    require(
        all(len(row) == len(header) and all(map(math.isfinite, row)) for row in rows),
        "Invalid trace",
    )
    require(all(a[0] < b[0] for a, b in zip(rows, rows[1:])), "Unordered axis")
    return rows, checks


def crossing(xs, ys, level, rising):
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        if (a < level <= b) if rising else (a > level >= b):
            yield xs[i] + (xs[i + 1] - xs[i]) * (level - a) / (b - a)


def close(observed, expected, tol=2e-5):
    require(
        math.isclose(observed, expected, rel_tol=tol, abs_tol=1e-15),
        f"Cross-check failed: {observed} vs {expected}",
    )


def metrics(record, data, checks):
    """Re-derive quantities from CSV samples and cross-check against ngspice meas."""
    x, y, family = data[record["x"]], data[record["y"]], record["family"]
    result = {"min": min(y), "max": max(y), "p2p": max(y) - min(y)}
    close(min(y), checks["low"])
    close(max(y), checks["high"])
    if family == "ota":
        log_axis = list(map(math.log10, x))
        fc = 10 ** next(crossing(log_axis, y, 0, False))
        # ngspice interpolates on linear frequency, Python on log frequency.
        close(fc, checks["unity"], 0.001)
        close(fc, 1e7 * 10 ** checks["logcross"], 2e-6)
        phase = data["phase_deg"][0]
        require(90 < y[0] < 105 and -10 < phase < 0, "Unexpected OTA bias or polarity")
        result.update(unity_hz=fc, gain_first_db=y[0], phase_first_deg=phase)
    elif family == "sha":
        record.update(start=2e-8, stop=3.95e-7, target=0.3, tolerance=0.001)
        start, end = x.index(record["start"]), x.index(record["stop"])
        close(y[end], checks["readout"])
        require(
            y[0] < -0.29 and y[-1] > 0.29 and data["vin_v"][-1] < -0.29, "Hold error"
        )
        last_bad = max(i for i in range(start, end + 1) if abs(y[i] - 0.3) > 0.001)
        close(x[last_bad], checks["endbad"])
        result.update(
            settling_s=x[last_bad + 1] - x[start] if last_bad < end else None,
            readout_error_v=y[end] - 0.3,
            hold_error_v=y[-1] - 0.3,
        )
    elif family == "ldo":
        close(y[0], checks["before"])
        close(max(data["iload_a"]), record["conditions"]["high_a"])
        require(1.19 < y[0] < 1.21 and min(y) < y[0] < max(y), "LDO transient failed")
        require(
            max(abs(a - b * 0.625) for a, b in zip(data["vfb_v"], y)) < 1e-4,
            "Divider error",
        )
        result.update(undershoot_v=y[0] - min(y))
    elif family == "schmitt":
        upper = next(crossing(data["vin_v"], y, 0.9, False))
        lower = next(crossing(data["vin_v"], y, 0.9, True))
        close(upper, checks["upper"])
        close(lower, checks["lower"])
        require(upper > 0.9 > lower, "Missing hysteresis")
        result.update(hyst_v=upper - lower, upper_v=upper, lower_v=lower)
    elif family == "ring":
        times = list(crossing(x, y, 0.9, True))
        require(len(times) >= 3, "Missing oscillations")
        period = times[1] - times[0]
        close(period, checks["period"])
        close(times[-1] - times[-2], period, 0.005)
        result.update(period_s=period)
    elif family == "rectifier":
        avg = sum(
            (y[i] + y[i - 1]) * (x[i] - x[i - 1]) / 2 for i in range(1, len(x))
        ) / (x[-1] - x[0])
        close(avg, checks["dcvalue"])
        require(
            0.8 < avg < 1.5 and abs(y[0] - y[-1]) < 1e-4, "Unexpected rectifier output"
        )
        result.update(average_v=avg)
    return result


def case(family, ordinal, outdir, version, refine=False):
    deck, header, y, conditions = build(family, ordinal)
    command, n, _ = PLANS[family]
    if refine:
        # Halve export interval and maximum integration step, or double AC density.
        words = command.split()
        if words[0] == "ac":
            words[2] = str(int(words[2]) * 2)
        else:
            for index in (1, 4):
                token = words[index]
                words[index] = f"{float(token[:-1]) / 2:g}{token[-1]}"
        deck = deck.replace(command, " ".join(words))
        n = 2 * n - 1
    rows, checks = simulate(deck, n, header)
    name = f"{family}_{ordinal}"
    csv_name = name + ".csv"
    with (outdir / csv_name).open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    units = {"s": "s", "v": "V", "a": "A", "hz": "Hz", "deg": "deg", "db": "dB"}
    record = {
        "id": name,
        "family": family,
        "csv": csv_name,
        "conditions": conditions,
        "source": "schematic simulation",
        "simulator": version,
        "sha256": digest((outdir / csv_name).read_bytes()),
        "source_sha256": DECKS[family],
        "deck_sha256": digest(deck.encode()),
        "analysis": "ac" if family == "ota" else "transient",
        "x": header[0],
        "y": y,
        "units": {c: units[c.split("_")[-1]] for c in header},
        "points": len(rows),
        "ngspice_meas": checks,
    }
    record["metrics"] = metrics(record, dict(zip(header, zip(*rows))), checks)
    return record


def simulator_version():
    version_text = subprocess.check_output(["ngspice", "-v"], text=True)
    return re.search(r"ngspice-\d+(?:\.\d+)*", version_text).group()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", type=Path, help="New or empty output directory")
    out = parser.parse_args().outdir
    if not shutil.which("ngspice"):
        parser.error("Install ngspice and add it to PATH.")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error("Please select a new or empty directory.")
    version = simulator_version()
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for family in DECKS:
        for ordinal in range(1, 5):
            record = case(family, ordinal, out, version)
            print(record["id"], record["metrics"])
            results.append(record)
    (out / "manifest.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
