"""Paired replay of two development cases against the frozen v2.2.0 source."""

import io
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import pptx

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = Path("skills/figfet/scripts")
OLD = "4f617406be397204c8a48eaedbcf15851bc8d3ed"
CASES = {
    "mixer": (
        "f67298499a6f0f72e8d6932ec791b0ef426b0c206c3177dc95eccd5eb3d33bff",
        "100Meg)",
        "90Meg)",
        2,
        "mixer_samples.json",
    ),
    "bandgap": (
        "9c6585d6d9eaff21401e10abca15e191dc5aa7819dc329e288f41e4c74bebbec",
        "53.1k",
        "51k",
        1,
        "bandgap.csv",
    ),
}
sys.path.insert(0, str(ROOT / SCRIPTS))
from native_page import read_page  # noqa: E402


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def run(root, *args, check=True):
    return subprocess.run(
        args,
        cwd=root,
        text=True,
        capture_output=True,
        check=check,
        timeout=90,
        env={k: v for k, v in os.environ.items() if k != "PYTHONPATH"},
    )


def reference(key, source, changed):
    """Run a known deck independently. No calls to either version's simulator or plot code."""
    expected, a, b, n, _ = CASES[key]
    require(sha256(source.encode()).hexdigest() == expected and source.count(a) == n, key)
    text = source.replace(a, b) if changed else source
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / (key + ".cir")
        path.write_text(text, encoding="ascii")
        run(tmp, "ngspice", "-n", "-b", path.name)
        data = path.with_suffix(".dat").read_bytes()
    rows = [tuple(map(float, row.split())) for row in data.decode().splitlines()[1:]]
    facts = dict(
        deck_sha256=sha256(text.encode()).hexdigest(),
        solver_output_sha256=sha256(data).hexdigest(),
    )
    if key == "mixer":
        require(
            len(rows) == 8001
            and all(
                len(row) == 13 and abs(row[0] - j * 25e-12) < 1e-15
                for j, row in enumerate(rows)
            ),
            "Unexpected transient record",
        )
        rows = rows[4000:-1]

        def peak(i, j, mhz):
            return (
                2000
                / len(rows)
                * math.hypot(
                    *(
                        math.fsum(
                            (r[i] - r[j]) * fun(math.tau * mhz * 1e6 * r[0]) for r in rows
                        )
                        for fun in (math.sin, math.cos)
                    )
                )
            )

        rf = max(range(10, 131, 10), key=lambda f: peak(1, 2, f))
        lo = max(range(10, 131, 10), key=lambda f: peak(3, 4, f))
        dominant = max(range(10, 51, 10), key=lambda f: peak(6, 5, f))
        require(
            rf == 110 and lo == (90 if changed else 100) and dominant == rf - lo,
            "Tone mismatch",
        )
        out = peak(6, 5, dominant)
        facts.update(
            points=len(rows),
            rf_mhz=rf,
            lo_mhz=lo,
            if_mhz=dominant,
            if_peak_mv=round(out, 6),
            gain_db=round(20 * math.log10(out / peak(1, 2, rf)), 6),
        )
        return facts, None
    require([r[0] for r in rows] == list(range(-40, 126)), "Unexpected DC grid")
    r2 = 51000 if changed else 53100
    dc = {t: 1000 * ref for t, _, _, _, _, ref, _, _ in rows}
    # Infinite-gain approximation. Evaluate the logarithm of Is directly.
    analytic = []
    for t in dc:
        tk = 273.15 + t
        vt = 8.617333262e-5 * tk
        i = vt * math.log(8) / 5600
        log_is = math.log(1e-16) + 3 * math.log(tk / 300.15) + 1.11 / vt * (tk / 300.15 - 1)
        analytic.append(1000 * (vt * (math.log(i / 1.01) - log_is) + i * r2))
    facts.update(
        points=len(rows),
        r2_kohm=r2 / 1000,
        simulated_pp_mv=round(max(dc.values()) - min(dc.values()), 6),
        analytic_pp_mv=round(max(analytic) - min(analytic), 6),
    )
    return facts, dc


def inspect(slide, key, expected):
    """Decode coordinates in the native output with its own tick labels."""
    size, marks = read_page(slide)
    facts, dc = expected
    labels = {m.text for m in marks if m.text}
    digest = sha256(repr((size, [m.signature for m in marks])).encode()).hexdigest()
    panel = [m for m in marks if any(g.startswith("(d)") for g in m.groups)]
    result = dict(native_sha256=digest)
    if key == "mixer":
        ticks = sorted(
            (m.center[0], float(m.text))
            for m in panel
            if m.text.isdigit() and m.center[1] > 351
        )
        (u, a), (v, b) = ticks[0], ticks[-1]
        (stem,) = [m for m in panel if m.name == "Mixing product" and m.ink == "#0000FF"]
        freq = a + (stem.a[0] - u) * (b - a) / (v - u)
        rf, lo = facts["rf_mhz"], facts["lo_mhz"]
        wanted = {f"{k} MHz" for k in (rf - lo, rf + lo, 3 * lo - rf, 3 * lo + rf)}
        observed = {s for s in labels if re.fullmatch(r"[0-9]+ MHz", s)}
        required = {
            f"fLO = {lo} MHz",
            f"fRF = {rf} MHz",
            f"vIF = {facts['if_peak_mv']:.2f} mV peak",
            f"{facts['gain_db']:.2f} dB",
        }
        result.update(
            stem_mhz=round(freq, 4),
            labels=sorted(
                s
                for s in labels
                if s.startswith(("fLO =", "vIF =")) or s in observed or s.endswith(" dB")
            ),
        )
        good = wanted == observed and required <= labels and abs(freq - facts["if_mhz"]) < 0.001
    else:
        ticks = sorted(
            (m.center[1], float(m.text))
            for m in panel
            if re.fullmatch(r"1[0-9]{3}\.\d", m.text)
        )
        (u, a), (v, b) = ticks[0], ticks[-1]
        pts = sorted(m.center for m in panel if m.name == "DC operating point")
        markers = [*range(-40, 101, 20), 125]
        require(len(pts) == len(markers), "Unexpected marker count")
        mv = [a + (y - u) * (b - a) / (v - u) for _, y in pts]
        err = max(abs(value - dc[t]) for t, value in zip(markers, mv))
        tick_x = {m.text: m.center[0] for m in panel if m.text in ("−40", "125")}
        temperatures = [
            -40 + (x - tick_x["−40"]) * 165 / (tick_x["125"] - tick_x["−40"]) for x, _ in pts
        ]
        delta_t = max(abs(t - m) for t, m in zip(temperatures, markers))
        off_scale = sum(not b <= value <= a for value in mv)
        result.update(
            max_marker_error_c=round(delta_t, 6),
            max_marker_error_mv=round(err, 6),
            outside_frame=off_scale,
            labels=sorted(s for s in labels if " kΩ" in s or " mV p" in s),
        )
        value = f"{facts['analytic_pp_mv']:.2f} mV "
        good = (
            f"{facts['r2_kohm']:g} kΩ" in labels
            and any(s.startswith(value) for s in labels)
            and err < 0.001
            and delta_t < 0.001
            and off_scale == 0
        )
    return dict(status="matched" if good else "inconsistent", **result)


def trial(src, key, expected):
    """Use the same legacy command sequence for both methods."""
    digest, a, b, n, cache = CASES[key]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "scripts"
        shutil.copytree(src, root, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        path = root / (key + ".cir")
        source = path.read_text(encoding="ascii")
        require(sha256(source.encode()).hexdigest() == digest and source.count(a) == n, key)

        def build(stage, ref):
            call = run(
                root, sys.executable, "-B", "studio.py", stage, "--only", key, check=False
            )
            output = root / stage / (key + ".pptx")
            if call.returncode:
                reason = call.stderr.strip().splitlines()[-1]
                blocked = stage == "deck_only" and "disagree" in reason and not output.exists()
                return dict(status="blocked" if blocked else "failed", diagnostic=reason)
            return inspect(output, key, ref)

        original = build("original", expected[0])
        path.write_text(source.replace(a, b), encoding="ascii")
        stale = build("deck_only", expected[1])
        replay = run(root, sys.executable, "-B", "sample_" + key + ".py")
        (root / cache).write_text(replay.stdout, encoding="ascii")
        updated = build("new_samples", expected[1])
        return dict(original=original, deck_only=stale, new_samples=updated)


def compare():
    archive = subprocess.check_output(
        ["git", "archive", "--format=zip", OLD, str(SCRIPTS)], cwd=ROOT
    )
    result = dict(
        baseline=OLD,
        current_study_sources={
            name: sha256((ROOT / SCRIPTS / name).read_bytes()).hexdigest()
            for name in (
                "mixer.py",
                "sample_mixer.py",
                "bandgap.py",
                "sample_bandgap.py",
                "study_sources.py",
            )
        },
        python=platform.python_version(),
        python_pptx=pptx.__version__,
        ngspice=next(
            s.strip("* ")
            for s in run(ROOT, "ngspice", "--version").stdout.splitlines()
            if "ngspice-" in s
        ),
    )
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            z.extractall(tmp)
        for key in CASES:
            old = Path(tmp) / SCRIPTS
            cache = CASES[key][-1]
            require(
                (old / cache).read_text() == (ROOT / SCRIPTS / cache).read_text(),
                "Initial samples differ",
            )
            source = (old / (key + ".cir")).read_text(encoding="ascii")
            expected = [reference(key, source, change) for change in (False, True)]
            before = trial(old, key, expected)
            after = trial(ROOT / SCRIPTS, key, expected)
            same = (
                before["original"] == after["original"]
                and before["original"]["status"] == "matched"
            )
            result[key] = dict(
                oracle=[v[0] for v in expected],
                same_original=same,
                frozen=before,
                current=after,
            )
    return result


if __name__ == "__main__":
    report = compare()
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))
    for name in CASES:
        case = report[name]
        require(case["same_original"], f"{name}: original changed")
        require(case["current"]["deck_only"]["status"] == "blocked", f"{name}: stale result")
        require(case["current"]["new_samples"]["status"] == "matched", f"{name}: update failed")
