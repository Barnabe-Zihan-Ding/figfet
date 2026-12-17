"""Bind a public fixture to explicit measurement definitions. Do not pass in answers."""


def config(r):
    d = {k: v for k, v in r.items() if k not in ("metrics", "ngspice_meas")}
    d.update(
        {
            "sha": dict(end_error=True, ylabel="Differential output"),
            "ota": dict(phase_deg="phase_deg"),
            "ring": dict(event="period", threshold=0.9),
            "ldo": dict(
                event="undershoot", trigger="iload_a", trigger_label="Load current"
            ),
            "rectifier": dict(
                event="average", trigger="vin_v", trigger_label="RF input"
            ),
            "schmitt": dict(event="hysteresis", threshold=0.9, trigger="vin_v"),
        }[r["family"]]
    )
    return d
