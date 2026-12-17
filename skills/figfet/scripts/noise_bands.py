"""Integrate continuous single-sideband noise in linear power per hertz."""

from bisect import bisect_left
import math


def positive(value):
    if isinstance(value, bool) or value is None:
        raise ValueError("frequency must be positive and finite")
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("frequency must be positive and finite")
    return value


def window(cfg, x):
    """Resolve the requested observation interval without discarding its units."""
    if ("start" in cfg) != ("stop" in cfg):
        raise ValueError("give both start and stop in Hz")
    limits = cfg.get("band_edges_hz")
    edges = []
    if isinstance(limits, list):
        edges = [positive(f) for f in limits]
        if len(edges) < 3 or any(a >= b for a, b in zip(edges, edges[1:])):
            raise ValueError("give at least three increasing band edges in Hz")
    elif limits != "decades" and "band_edges_hz" in cfg:
        raise ValueError("use a frequency list or 'decades' for band_edges_hz")
    lo = positive(cfg.get("start", edges[0] if edges else x[0]))
    hi = positive(cfg.get("stop", edges[-1] if edges else x[-1]))
    if not x[0] <= lo < hi <= x[-1]:
        raise ValueError("the integration window must lie inside the offset sweep")
    if edges and (lo, hi) != (edges[0], edges[-1]):
        raise ValueError("band edges must span the requested integration window")
    if limits == "decades":
        interior = [
            10.0**k
            for k in range(math.floor(math.log10(lo)) + 1, math.ceil(math.log10(hi)))
            if lo < 10.0**k < hi
        ]
        if not interior:
            raise ValueError("no interior decade boundary, specify band edges in Hz")
        edges = [lo, *interior, hi]
    if "start" in cfg:
        cfg.update(start=lo, stop=hi)
    if edges:
        cfg["band_edges_hz"] = edges
    return lo, hi, edges


def density(db):
    try:
        p = 10.0 ** (db / 10)
    except OverflowError as err:
        raise ValueError("check phase-noise density and units") from err
    if not math.isfinite(p) or p <= 0:
        raise ValueError("check phase-noise density and units")
    return p


def cumulative(x, power):
    # Each trapezoid includes both sidebands, hence no remaining factor of 1/2.
    increments = [(b - a) * (u + v) for a, b, u, v in zip(x, x[1:], power, power[1:])]
    sums = [0.0]
    for value in increments:
        if value <= 0 or not math.isfinite(sums[-1] + value):
            raise ValueError("invalid integrated noise, check frequency and density")
        sums.append(sums[-1] + value)
    return sums, increments


def rms(phase_variance, carrier):
    return math.sqrt(phase_variance) / (math.tau * carrier)


def integrate_noise(x, y, carrier, spur_policy):
    """Return cumulative RMS time jitter in seconds at the supplied offsets."""
    carrier = positive(carrier)
    if spur_policy != "continuous_only" or len(x) != len(y) or len(x) < 2:
        raise ValueError("require continuous_only SSB data on matching offsets")
    sums, _ = cumulative([positive(t) for t in x], [density(p) for p in y])
    return [rms(v, carrier) for v in sums]


def analyze_noise(x, y, cfg, warnings):
    """Return cropped SSB samples, optional cumulative data and additive band metrics."""
    if x[0] <= 0:
        raise ValueError("offset must be positive")
    lo, hi, edges = window(cfg, x)
    carrier = positive(cfg["carrier_hz"]) if "carrier_hz" in cfg else None
    if carrier is not None:
        cfg["carrier_hz"] = carrier
    continuous = cfg.get("spur_policy") == "continuous_only"
    if edges and not continuous:
        raise ValueError("band contributions require continuous_only SSB data")
    if carrier and "spur_policy" in cfg and not continuous:
        raise ValueError("require continuous_only SSB data before integrating jitter")
    if not continuous and "start" in cfg:
        raise ValueError("an integration window requires continuous_only SSB data")
    if not carrier and not edges and "start" not in cfg:
        warnings.append(
            "Absolute jitter needs a carrier and a continuous SSB spectrum."
        )
        return x, y, [], {}
    if not continuous:
        warnings.append("Separate discrete lines before integrating SSB noise.")
        return x, y, [], {}

    # Interpolate only at requested boundaries. Keep raw values at all measured offsets.
    power = [density(p) for p in y]
    axis = sorted({t for t in x if lo <= t <= hi} | {lo, hi, *edges})
    values, db = [], []
    for t in axis:
        i = bisect_left(x, t)
        if x[i] == t:
            values.append(power[i])
            db.append(y[i])
        else:
            left = (x[i] - t) / (x[i] - x[i - 1])
            right = (t - x[i - 1]) / (x[i] - x[i - 1])
            values.append(left * power[i - 1] + right * power[i])
            db.append(10 * math.log10(values[-1]))
    if any(
        a < hi and b > lo and b / a > 1.5 and abs(u - v) > 3
        for a, b, u, v in zip(x, x[1:], y, y[1:])
    ):
        warnings.append(
            "Sparse, steep phase-noise intervals. Check convergence on a finer sweep."
        )
    sums, increments = cumulative(axis, values)
    total = math.fsum(increments)
    sums[-1] = total
    metrics = {}
    if carrier:
        trace = [rms(v, carrier) for v in sums]
        metrics["jitter_s"] = trace[-1]
    else:
        trace = [100 * (v / total) for v in sums]
        metrics["variance_pct"] = 100.0
        warnings.append(
            "Only relative variance is available without a carrier frequency."
        )

    parts = []
    for i, (a, b) in enumerate(zip(edges, edges[1:]), 1):
        # Sum each interval directly to retain small terms beside a large close-in skirt.
        value = math.fsum(increments[bisect_left(axis, a) : bisect_left(axis, b)])
        fraction = 100 * (value / total)
        parts.append((fraction, a, b))
        key = f"band_{i}_"
        metrics[key + "low_hz"] = a
        metrics[key + "high_hz"] = b
        metrics[key + "variance_pct"] = fraction
        if carrier:
            metrics[key + "jitter_s"] = rms(value, carrier)
    if parts:
        winner, runner = sorted(parts, reverse=True)[:2]
        if not math.isclose(winner[0], runner[0], rel_tol=1e-10):
            fraction, a, b = winner
            metrics.update(
                dominant_low_hz=a, dominant_high_hz=b, dominant_variance_pct=fraction
            )
        else:
            warnings.append("The largest variance share is tied across multiple bands.")
    return axis, db, trace, metrics
