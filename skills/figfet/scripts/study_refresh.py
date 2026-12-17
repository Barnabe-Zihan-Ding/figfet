"""Run one supported, pinned ngspice variant and save a new editable study."""

import argparse
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess

import bandgap
import mixer
from native_page import read_page
import sample_bandgap
import sample_mixer
from study_sources import configured
from symbols import finish_deck
from verify_drawing import extract


def _mixer(text, lo):
    cols = sample_mixer.simulate(text)
    _, rp, rn, lp, ln, on, op, i1, i2, i3, i4, i5, i6 = cols
    data = sample_mixer.samples(cols, lo)
    deck, spec = mixer.mixer(data=data, lo_mhz=lo)
    rf = mixer.RF_MHZ
    target = rf - lo

    def peak(positive, negative, frequency):
        values = [p - n for p, n in zip(positive, negative)]
        return abs(sample_mixer.tone(values, frequency // mixer.BIN_MHZ))

    # Check both source bins on the unthinned record. Reject a wrong output sign.
    incident = peak(rp, rn, rf)
    if abs(incident - 0.020) > 1e-5 or abs(peak(lp, ln, lo) - 0.50) > 1e-5:
        raise ValueError("Simulated differential drive disagrees with the deck")
    for j in range(sample_mixer.N):
        residual = max(
            abs(i1[j] + i2[j] - 200e-6), abs(i1[j] - i3[j] - i4[j]), abs(i2[j] - i5[j] - i6[j])
        )
        if residual > 1e-9:
            raise ValueError(f"Tail or steering current residual at sample {j}")
        if abs(rp[j] - rn[j]) > 0.001 and abs(lp[j] - ln[j]) > 0.3:
            if (rp[j] - rn[j]) * (lp[j] - ln[j]) * (op[j] - on[j]) <= 0:
                raise ValueError(f"Incorrect output polarity at sample {j}")
    out = peak(op, on, target)
    gain = 20 * math.log10(out / incident)
    limit = mixer.SPECTRA[lo][0]
    facts = dict(
        conditions=dict(
            rf_mhz=rf,
            lo_mhz=lo,
            sample_rate_ghz=40,
            start_ns=100,
            record_ns=100,
            samples=sample_mixer.N,
            records=1,
            window="rectangular",
            transient_noise=False,
            steering_window_ns=2000 / lo,
            spectrum_upper_mhz=limit,
            display_floor_db=-40,
            voltage="op - on",
            reference="rfp - rfn",
        ),
        metrics=dict(
            if_mhz=target, if_peak_mv=out * 1000, rf_peak_mv=incident * 1000, voltage_gain_db=gain
        ),
        caption=(
            f"Double-balanced mixer at {rf} MHz RF and {lo} MHz LO. The simulated "
            f"differential output has a {target} MHz component of {1000 * out:.2f} mV peak "
            f"({gain:.2f} dB voltage gain). The spectrum shows positive bins up to "
            f"{limit} MHz above a −40 dB display floor. Time starts at 100 ns."
        ),
    )
    header = "time_s rfp_v rfn_v lop_v lon_v on_v op_v i1_a i2_a i3_a i4_a i5_a i6_a"
    return deck, spec, header, zip(*cols), "mixer_samples.json", json.dumps(data) + "\n", facts


def _bandgap(text, kohm):
    rows = sample_bandgap.simulate(text)
    r2 = round(1000 * kohm)
    cache = sample_bandgap.marker_csv(rows)
    deck, spec = bandgap.bandgap(data=bandgap.samples(cache), r2_ohm=r2)
    simulated = []
    analytic = []
    for t, x, y, e2, e3, ref, gate, supply in rows:
        current = -supply / 3
        estimate = sum(bandgap.terms(t, r2))
        if (
            current <= 0
            or not 0 < gate < 1.8
            or abs((y - x) * 1e6 - gate) > 2e-5
            or abs((ref - e3) / r2 - current) > 2e-12
            or abs((y - e2) / bandgap.R1 - current) > 2e-12
            or abs(ref - estimate) > 15e-6
        ):
            raise ValueError(f"Unexpected DC operating point at {t:g} °C")
        simulated.append(ref)
        analytic.append(estimate)
    sp = (max(simulated) - min(simulated)) * 1000
    ap = (max(analytic) - min(analytic)) * 1000
    facts = dict(
        conditions=dict(
            r1_kohm=bandgap.R1 / 1000,
            r2_kohm=kohm,
            start_c=-40,
            end_c=125,
            step_c=1,
            points=len(rows),
            markers=len(sample_bandgap.MARKERS),
            load="open circuit",
        ),
        metrics=dict(
            simulated_peak_to_peak_mv=sp,
            analytic_peak_to_peak_mv=ap,
            simulated_vref_min_v=min(simulated),
            simulated_vref_max_v=max(simulated),
        ),
        caption=(
            f"Unloaded bandgap with R2 = {kohm:g} kΩ. From −40 to 125 °C the reference "
            f"varies by {ap:.2f} mV peak to peak analytically and {sp:.2f} mV in the "
            "finite-gain DC sweep. Lines show the model and circles show selected DC points."
        ),
    )
    header = "temp_c vx_v vy_v ve2_v ve3_v vref_v vgate_v ivdd_a"
    return deck, spec, header, rows, "bandgap.csv", cache, facts


def refresh(study, output, value=None):
    """Run an isolated study. Keep the original source, cache and artwork intact."""
    folder = Path(output)
    if folder.exists():
        raise FileExistsError("Choose a fresh output directory for this revision")
    text, setting = configured(study, value)
    result = {"mixer": _mixer, "bandgap": _bandgap}[study](text, setting)
    deck, spec, header, rows, cache_name, cache, facts = result
    folder.mkdir(parents=True)
    (folder / f"{study}.cir").write_text(text, encoding="ascii")
    (folder / cache_name).write_text(cache, encoding="ascii")
    with (folder / "raw.csv").open("w", newline="", encoding="ascii") as src:
        writer = csv.writer(src)
        writer.writerow(header.split())
        writer.writerows(rows)
    (folder / f"{study}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    slide = folder / f"{study}.pptx"
    finish_deck(deck).save(slide)
    _, marks = read_page(slide)
    _, errors = extract(marks, spec)
    if errors:
        raise ValueError("Native connectivity check failed: " + str(errors[:5]))
    version = subprocess.check_output(["ngspice", "--version"], text=True, timeout=10)
    report = dict(
        study=study,
        source="teaching model, schematic simulation",
        **facts,
        simulator=next(
            (s.strip("* ") for s in version.splitlines() if "ngspice-" in s), "ngspice"
        ),
        verified_pins=len(spec["pins"]),
        sha256={p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir())},
    )
    (folder / "study.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="study", required=True)
    for key, flag, hint in (
        ("mixer", "--lo-mhz", "LO in MHz (80, 90 or 100)"),
        ("bandgap", "--r2-kohm", "R2 in kΩ (50.0 to 56.0, step 0.1)"),
    ):
        task = commands.add_parser(key)
        task.add_argument("output", type=Path)
        task.add_argument(flag, type=float, dest="value", help=hint)
    args = cli.parse_args()
    try:
        print(refresh(args.study, args.output, args.value)["caption"])
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        cli.error(str(exc))
