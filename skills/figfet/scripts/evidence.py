"""Read physical records, plan admissible views and compute full-resolution metrics."""

from dataclasses import dataclass
from pathlib import Path
import csv
import hashlib
import io
import json
import math
import statistics

from artwork_text import require_english
from noise_bands import analyze_noise, integrate_noise as integrate_noise


def digest(data):
    return hashlib.sha256(data).hexdigest()


def number(value):
    v = float(value)
    if not math.isfinite(v):
        raise ValueError("non-finite sample or setting")
    return v


def read_table(path, expected=None):
    raw = Path(path).read_bytes()
    if expected is not None and digest(raw) != expected:
        raise ValueError(
            "source hash changed; confirm the new conditions and update the record"
        )
    source = io.StringIO(raw.decode("utf-8-sig"), newline="")
    first = source.readline()
    source.seek(0)
    rows = csv.reader(source, delimiter="\t" if "\t" in first else ",", strict=True)
    names = [s.strip() for s in next(rows, [])]
    if len(names) < 2 or not all(names) or len(names) != len(set(names)):
        raise ValueError("need distinct, nonempty column headers")
    cols = {n: [] for n in names}
    for i, row in enumerate(rows, 2):
        if len(row) != len(names):
            raise ValueError(f"wrong number of fields in row {i}")
        for name, v in zip(names, row):
            cols[name].append(v)
    if len(cols[names[0]]) < 2:
        raise ValueError("need at least two samples")
    return cols, digest(raw)


def column(table, key):
    if key not in table:
        raise ValueError(f"missing column {key}")
    try:
        return [number(v) for v in table[key]]
    except ValueError as err:
        raise ValueError(
            f"invalid value in {key}; preserve failures separately"
        ) from err


def suggest(table):
    """Offer questions, never infer provenance or measurements from a filename."""
    by_lower = {s.lower(): s for s in table}
    for standard, headers in [
        ("offset_hz", ("offset frequency (hz)", "offset (hz)", "offset_frequency_hz")),
        (
            "noise_dbc_hz",
            ("phase noise (dbc/hz)", "ssb phase noise (dbc/hz)", "phase_noise_dbc_hz"),
        ),
    ]:
        matches = [by_lower[h] for h in headers if h in by_lower]
        if len(matches) == 1 and standard not in by_lower:
            by_lower[standard] = matches[0]
    options = []
    for axis, mode, response, question in [
        (
            "time_s",
            "transient",
            "vout_v",
            "When does the output enter and stay in the error band?",
        ),
        ("frequency_hz", "ac", "gain_db", "Where does the magnitude cross unity?"),
        (
            "offset_hz",
            "phase_noise",
            "noise_dbc_hz",
            "How does integrated jitter build up over offset frequency?",
        ),
        (
            "temp_c",
            "sweep",
            "vref_v",
            "What is the reference excursion over temperature?",
        ),
        ("load_a", "power", "pout_w", "Where is conversion efficiency highest?"),
        ("sample", "statistics", "error_v", "How large is the observed error tail?"),
    ]:
        if axis in by_lower and response in by_lower:
            cfg = dict(analysis=mode, x=by_lower[axis], y=by_lower[response])
            for name in {"ac": ["phase_deg"], "power": ["pin_w"]}.get(mode, []):
                if name in by_lower:
                    cfg[name] = by_lower[name]
            if mode == "sweep":
                cfg.update(xlabel="Temperature", ylabel="Reference voltage")
            if mode == "transient" and "iload_a" in by_lower:
                cfg.update(trigger=by_lower["iload_a"], trigger_label="Load current")
                question = "How far does the output dip from its pre-step value?"
            options.append(dict(question=question, fields=cfg))
    return options


def paired(a, b, factor):
    """Only a declared, single changed condition can support a matched contrast."""
    for key in (
        "analysis",
        "family",
        "expected_sign",
        "x",
        "y",
        "units",
        "source",
        "start",
        "stop",
        "target",
        "tolerance",
        "phase_deg",
        "carrier_hz",
        "spur_policy",
        "band_edges_hz",
        "sample_rate_hz",
        "tone_hz",
        "pin_w",
        "trigger",
        "event",
        "threshold",
        "end_error",
        "xlabel",
        "ylabel",
        "trigger_label",
        "reference",
        "stage",
        "noise",
        "averages",
        "signal",
        "domain",
    ):
        if a.get(key) != b.get(key):
            raise ValueError(f"incompatible measurement definition: {key}")
    ca, cb = a.get("conditions", {}), b.get("conditions", {})
    if not a.get("source") or not a.get("units") or not a.get("y"):
        raise ValueError("confirm source, quantities and units before comparison")
    if (
        not isinstance(ca, dict)
        or not isinstance(cb, dict)
        or ca.keys() != cb.keys()
        or factor not in ca
    ):
        raise ValueError("incomplete condition keys")
    if any(v is None or v == "" for v in [*ca.values(), *cb.values()]):
        raise ValueError("undefined condition")
    changed = {k for k in ca if ca[k] != cb[k]}
    if changed != {factor}:
        raise ValueError(f"expected only {factor} to change, found {sorted(changed)}")
    return True


def settled(x, y, start, stop, target, tolerance):
    if tolerance <= 0 or not x[0] <= start < stop <= x[-1]:
        raise ValueError("invalid observation window or tolerance")
    idx = [i for i, t in enumerate(x) if start <= t <= stop]
    if len(idx) < 2 or not math.isclose(x[idx[-1]], stop, rel_tol=1e-10, abs_tol=1e-18):
        raise ValueError("need samples in the window and at the declared readout")
    last_bad = max(
        (i for i in idx if abs(y[i] - target) > tolerance), default=idx[0] - 1
    )
    return {
        "settling_s": x[last_bad + 1] - start if last_bad < idx[-1] else None,
        "readout_error_v": y[idx[-1]] - target,
    }


def cross(f, g):
    values = []
    for i, a in enumerate(g[:-1]):
        b = g[i + 1]
        if a == 0:
            values.append(f[i])
        if a * b < 0:
            values.append(
                math.exp(math.log(f[i]) + a / (a - b) * math.log(f[i + 1] / f[i]))
            )
    if g[-1] == 0:
        values.append(f[-1])
    return values


def fft(v):
    if len(v) == 1:
        return v
    left, right = fft(v[::2]), fft(v[1::2])
    z = []
    for k, b in enumerate(right):
        angle = -math.tau * k / len(v)
        z.append(complex(math.cos(angle), math.sin(angle)) * b)
    return [a + b for a, b in zip(left, z)] + [a - b for a, b in zip(left, z)]


def spectrum(x, y, sample_rate_hz, tone_hz):
    """One coherent, rectangular record. Exclude DC, include Nyquist."""
    n = len(y)
    fs = sample_rate_hz
    if (
        n < 8
        or n & (n - 1)
        or fs <= 0
        or any(
            not math.isclose((b - a) * fs, 1, rel_tol=1e-6) for a, b in zip(x, x[1:])
        )
    ):
        raise ValueError("need uniform power-of-two samples at the declared rate")
    k = tone_hz * n / fs
    if not 0 < round(k) < n // 2 or abs(k - round(k)) > 1e-7:
        raise ValueError("require a coherent in-band tone")
    k = round(k)
    bins = fft(y)
    power = [
        abs(z / n) ** 2 * (1 if i in (0, n // 2) else 2)
        for i, z in enumerate(bins[: n // 2 + 1])
    ]
    spur = max((i for i in range(1, len(power)) if i != k), key=power.__getitem__)
    if power[k] <= power[spur]:
        raise ValueError(
            "declared carrier is not dominant; verify the frequency and record"
        )
    if power[spur] <= power[k] * 1e-28:
        raise ValueError("unresolved carrier or spur")
    sn = sum(p for i, p in enumerate(power) if i not in (0, k))
    m = dict(
        sfdr_db=10 * math.log10(power[k] / power[spur]),
        sndr_db=10 * math.log10(power[k] / sn),
        spur_hz=spur * fs / n,
    )
    return (
        [i * fs / n for i in range(1, len(power))],
        [10 * math.log10(max(1e-30, p / power[k])) for p in power[1:]],
        m,
    )


@dataclass
class Panel:
    x: list
    y: list
    xlabel: str
    ylabel: str
    xu: str
    yu: str
    log: bool = False
    kind: str = "curve"
    highlight: str = "p2p"


@dataclass
class Record:
    config: dict
    metrics: dict
    panels: list
    withheld: list
    digest: str
    rows: int


def analyze(path, cfg):
    cfg = dict(cfg)
    table, h = read_table(path, cfg.get("sha256"))
    if not isinstance(cfg.get("conditions", {}), dict):
        raise ValueError("conditions must be a JSON object")
    if not isinstance(cfg.get("units"), dict):
        raise ValueError("units must be a JSON object")
    if cfg.get("event") and cfg["analysis"] != "transient":
        raise ValueError("event requires a transient record")
    json.dumps(cfg, allow_nan=False)
    x, y = (column(table, cfg[k]) for k in ("x", "y"))
    if any(b <= a for a, b in zip(x, x[1:])):
        raise ValueError(
            "axis must increase strictly; split repeated sweeps or use sample IDs"
        )
    mode = cfg["analysis"]
    units = cfg["units"]
    xu, yu = units[cfg["x"]], units[cfg["y"]]
    if not all(isinstance(v, str) and v.strip() for v in (xu, yu, cfg["source"])):
        raise ValueError("declare source and units")
    source_rows = len(x)
    m = {"min": min(y), "max": max(y), "p2p": max(y) - min(y)}
    a, b = cfg.get("xlabel"), cfg.get("ylabel")
    panels = []
    missing = []

    def need(u, v):
        if (xu, yu) != (u, v):
            raise ValueError(f"expected {u} and {v}")

    def aux(field, unit):
        name = cfg[field]
        if units.get(name) != unit and (units.get(name), unit) != ("deg", "°"):
            raise ValueError(f"{name} must use {unit}")
        return column(table, name)

    if mode == "transient":
        if xu != "s":
            raise ValueError("time must be in seconds")
        panels.append(Panel(x, y, a or "Time", b or "Output", xu, yu))
        fields = ["start", "stop", "target", "tolerance"]
        if all(k in cfg for k in fields):
            need("s", "V")
            start, stop, target, tol = [number(cfg[k]) for k in fields]
            if cfg.get("trigger"):
                missing.append(
                    "The settling view omits the trigger. Plot the trigger separately without the settling fields."
                )
            m.update(settled(x, y, start, stop, target, tol))
            cfg.update(start=start, stop=stop, target=target, tolerance=tol)
            if cfg.get("end_error"):
                m["hold_error_v"] = y[-1] - target
            idx = [i for i, t in enumerate(x) if start <= t <= stop]
            # Keep the full output on the left. Expand the last approach to the band.
            outside = [i for i in idx if abs(y[i] - target) > 6 * tol]
            if outside and m["settling_s"] is not None and outside[-1] < idx[-1] - 10:
                idx = [i for i in idx if i > outside[-1]]
            panels.append(
                Panel(
                    [x[i] - start for i in idx],
                    [y[i] - target for i in idx],
                    "Elapsed time",
                    "Output error",
                    "s",
                    "V",
                    False,
                    "band",
                    "settling_s",
                )
            )
        else:
            missing.append(
                "Settling needs start, stop, target voltage and absolute tolerance."
            )
            if cfg.get("trigger"):
                name = cfg["trigger"]
                signal = column(table, name)
                m["trigger_p2p"] = max(signal) - min(signal)
                panels.insert(
                    0,
                    Panel(
                        x,
                        signal,
                        "Time",
                        cfg.get("trigger_label", "Input"),
                        "s",
                        units[name],
                        highlight="trigger_p2p",
                    ),
                )
        event = cfg.get("event")
        if event:
            if "settling_s" in m:
                raise ValueError("separate event and settling requests")
            need("s", "V")
            if event == "undershoot":
                m["undershoot_v"] = y[0] - min(y)
                panels[-1].highlight = "undershoot_v"
            elif event == "average":
                m["average_v"] = math.fsum(
                    (x[i] - x[i - 1]) * (y[i - 1] + y[i]) for i in range(1, len(x))
                ) / (2 * (x[-1] - x[0]))
                panels[-1].highlight = "average_v"
            elif event in ("period", "hysteresis"):
                threshold = cfg["threshold"] = number(cfg["threshold"])
                axis = x if event == "period" else aux("trigger", "V")
                up, down = [], []
                for i, (a0, b0) in enumerate(zip(y, y[1:])):
                    if a0 < threshold <= b0 or b0 <= threshold < a0:
                        weight = (threshold - a0) / (b0 - a0)
                        (up if b0 > a0 else down).append(
                            (1 - weight) * axis[i] + weight * axis[i + 1]
                        )
                if event == "period" and len(up) >= 2:
                    m["period_s"] = up[1] - up[0]
                    panels[-1].highlight = "period_s"
                elif (
                    event == "hysteresis"
                    and len(up) == len(down) == 1
                    and down[0] > up[0]
                ):
                    m.update(hyst_v=down[0] - up[0], upper_v=down[0], lower_v=up[0])
                    panels[-1].highlight = "hyst_v"
                else:
                    raise ValueError(
                        "check crossing count, threshold and inverting polarity"
                    )
            else:
                raise ValueError("unknown event")
    elif mode == "ac":
        if cfg.get("expected_sign") is not None and not cfg.get("phase_deg"):
            raise ValueError("polarity requires a phase column")
        m["gain_first_db"] = y[0]
        need("Hz", "dB")
        if min(x) <= 0:
            raise ValueError("frequency must be positive")
        zeros = cross(x, y)
        m["unity_crossings"] = len(zeros)
        if len(zeros) == 1:
            m["unity_hz"] = zeros[0]
        else:
            missing.append("No unique unity crossing. Inspect the full response.")
        panels.append(
            Panel(
                x,
                y,
                a or "Frequency",
                b or "Gain",
                "Hz",
                "dB",
                True,
                "curve",
                "unity_hz" if len(zeros) == 1 else "max",
            )
        )
        if cfg.get("phase_deg"):
            phase = aux("phase_deg", "°")
            m["phase_first_deg"] = phase[0]
            if cfg.get("expected_sign") is not None:
                sign = cfg["expected_sign"]
                if (
                    sign not in (-1, 1)
                    or sign * math.cos(math.radians(phase[0])) <= 1e-6
                ):
                    raise ValueError(
                        "low-frequency polarity disagrees with the declared reference"
                    )
            if len(zeros) == 1:
                import bisect

                j = max(1, min(len(x) - 1, bisect.bisect_left(x, zeros[0])))
                fraction = math.log(zeros[0] / x[j - 1]) / math.log(x[j] / x[j - 1])
                if abs(phase[j] - phase[j - 1]) > 180:
                    raise ValueError("unwrap phase before reading the crossover")
                m["phase_unity_deg"] = phase[j - 1] + fraction * (
                    phase[j] - phase[j - 1]
                )
            panels.append(
                Panel(
                    x,
                    phase,
                    "Frequency",
                    "Phase",
                    "Hz",
                    "°",
                    True,
                    "curve",
                    "phase_unity_deg" if len(zeros) == 1 else "phase_first_deg",
                )
            )
        missing.append(
            "Phase margin needs an independently verified return ratio and crossover."
        )
    elif mode == "phase_noise":
        need("Hz", "dBc/Hz")
        axis, db, trace, noise = analyze_noise(x, y, cfg, missing)
        m.update(noise, min=min(db), max=max(db), p2p=max(db) - min(db))
        key = "dominant_variance_pct" if "dominant_variance_pct" in noise else "max"
        panels.append(
            Panel(
                axis,
                db,
                "Offset frequency",
                "SSB phase noise",
                xu,
                yu,
                True,
                "curve",
                key,
            )
        )
        if trace:
            absolute = "jitter_s" in noise
            panels.append(
                Panel(
                    axis,
                    trace,
                    "Offset frequency",
                    "Integrated jitter" if absolute else "Cumulative variance",
                    xu,
                    "s" if absolute else "%",
                    True,
                    "curve",
                    "jitter_s" if absolute else "variance_pct",
                )
            )
    elif mode == "spectrum":
        need("s", "V")
        if (
            cfg.get("noise") not in ("enabled", "disabled", "unknown")
            or cfg.get("averages", 1) != 1
        ):
            raise ValueError("state the noise condition and use one record")
        f, p, r = spectrum(x, y, number(cfg["sample_rate_hz"]), number(cfg["tone_hz"]))
        m.update(r)
        panels.append(
            Panel(
                f,
                p,
                "Frequency",
                "Relative power",
                "Hz",
                "dBc",
                False,
                "curve",
                "sfdr_db",
            )
        )
    elif mode == "power":
        need("A", "W")
        pin = aux("pin_w", "W")
        if any(v <= 0 or o < 0 or o > v for v, o in zip(pin, y)):
            raise ValueError("check signs and power boundaries")
        eta = [100 * v / w for v, w in zip(y, pin)]
        loss = [w - v for v, w in zip(y, pin)]
        m.update(peak_pct=max(eta), loss_w=max(loss))
        log = min(x) > 0 and max(x) / min(x) > 50
        panels = [
            Panel(
                x, eta, "Load current", "Efficiency", "A", "%", log, "curve", "peak_pct"
            ),
            Panel(
                x, loss, "Load current", "Total loss", "A", "W", log, "curve", "loss_w"
            ),
        ]
    elif mode == "statistics":
        vals = sorted(y)
        m.update(median=statistics.median(y), sigma=statistics.stdev(y), n=len(y))
        vx, pct = [vals[0]], [0]
        for i, v in enumerate(vals, 1):
            vx.extend([v, v])
            pct.extend([pct[-1], 100 * i / len(vals)])
        panels = [
            Panel(
                vx, pct, b or "Value", "Empirical CDF", yu, "%", False, "step", "sigma"
            )
        ]
        missing.append("No yield inference without limits and failed-run accounting.")
    elif mode == "sweep":
        if not (a and b):
            raise ValueError("sweeps require meaningful xlabel and ylabel")
        panels = [Panel(x, y, a, b, xu, yu)]
    else:
        raise ValueError(f"unknown analysis {mode}")
    for panel in panels:
        if any(
            not isinstance(v, str) or not v.strip()
            for v in (panel.xlabel, panel.ylabel, panel.xu, panel.yu)
        ):
            raise ValueError("provide an English quantity and a unit on each axis")
        for word in (panel.xlabel, panel.ylabel, panel.xu, panel.yu, cfg["source"]):
            require_english(word)
        if not all(math.isfinite(v) for v in panel.x + panel.y):
            raise ValueError("non-finite derived value")
    json.dumps(m, allow_nan=False)
    return Record(cfg, m, panels, missing, h, source_rows)
