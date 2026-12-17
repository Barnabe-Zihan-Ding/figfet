"""Exercise the installed plot workflow against a closed-form synthetic oscillator."""

import argparse
import csv
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/figfet/scripts"))
import publish  # noqa: E402
import revise  # noqa: E402
import vco  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--width", choices=publish.WIDTHS, default="single")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    root = args.out
    root.mkdir(parents=True)
    sweep = root / "sweep.csv"
    with sweep.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["offset_hz", "phase_noise_dbc_hz"])
        for i in range(2501):
            f = 10 ** (3 + i / 500)
            writer.writerow([f, 10 * math.log10(vco.ssb(f))])

    low, high = vco.BAND
    cfg = dict(
        csv=sweep.name,
        sha256=publish.digest(sweep.read_bytes()),
        analysis="phase_noise",
        source="synthetic LC oscillator model",
        conditions=dict(code=vco.CODE, vctrl_v=vco.VCTRL, supply_v=vco.VDD),
        units=dict(offset_hz="Hz", phase_noise_dbc_hz="dBc/Hz"),
        x="offset_hz",
        y="phase_noise_dbc_hz",
        carrier_hz=vco.frequency(),
        spur_policy="continuous_only",
        start=low,
        stop=high,
        band_edges_hz="decades",
    )
    definition = root / "noise.json"
    publish.dump(definition, cfg)
    record = publish.record(definition)
    m = record.metrics
    reference = vco.jitter(low, high)
    if not math.isclose(m["jitter_s"], reference, rel_tol=1e-4):
        raise ValueError("integrated jitter differs from the closed form")
    for i, (a, b) in enumerate(((low, 1e6), (1e6, high)), 1):
        share = 100 * (vco.jitter(a, b) / reference) ** 2
        if abs(m[f"band_{i}_variance_pct"] - share) > 0.001:
            raise ValueError(
                "band variance differs by more than 0.001 percentage point"
            )
    if (m["dominant_low_hz"], m["dominant_high_hz"]) != (low, 1e6):
        raise ValueError("wrong dominant offset region")
    publish.build([record], root / "plot", width=args.width, render=args.render)
    revise.verify(root / "plot", [record])
    print(
        f"Model RMS {reference * 1e15:.6f} fs, integrated {m['jitter_s'] * 1e15:.6f} fs"
    )
    print(f"First-decade variance share {m['band_1_variance_pct']:.6f}%")


if __name__ == "__main__":
    main()
