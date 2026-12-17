"""LDO transient mechanism with miniature responses beside the electrical nodes.

The default example is a PMOS regulator with direct gate drive and a load
pulse. A unity small-signal transconductance magnitude and normalized output
capacitance are used. The divider AC current and output resistance are
neglected. The amplifier response is equivalent to a PI servo. These are
illustrative perturbations, drawn at independent vertical scales.
"""

import math
from check_wiring import audit
from node_wave import pulse
from symbols import (
    BLUE,
    INK,
    ORANGE,
    amp,
    annotate,
    canvas,
    circle,
    dot,
    fet,
    ground,
    group,
    label,
    line,
    resistor,
    signal_path,
    unit,
    GRID,
    dashed,
    source,
    sub,
)

NODES = ("iload", "vout", "vfb", "vg", "ip")
EVENTS = {"apply": ((0.0, 1),), "release": ((0.0, -1),), "pulse": ((0.0, 1), (8.0, -1))}
DEVICES = ("pmos", "nmos")


def transient(event="pulse", device="pmos"):
    """Return aligned samples. With τ = C = |gm| = 1, Vout' = Ip − Iload."""
    if event not in EVENTS or device not in DEVICES:
        raise ValueError("choose apply, release or pulse and pmos or nmos")
    edges = EVENTS[event]
    stop = edges[-1][0] + 8
    # The load step has two samples at each edge. Capacitor voltage stays continuous.
    times = [-2.0, -1.0]
    for n in range(int(stop * 20) + 1):
        t = n / 20
        if any(t == e for e, _ in edges):
            times.append(t)
        times.append(t)
    waves = {node: [] for node in NODES}
    for idx, t in enumerate(times):
        before = idx + 1 < len(times) and t == times[idx + 1]
        load = vo = ip = 0.0
        for edge, jump in edges:
            u = t - edge
            if u < 0 or (u == 0 and before):
                continue
            load += jump
            vo -= jump * u * math.exp(-u)
            ip += jump * (1 + (u - 1) * math.exp(-u))
        # Source motion matters for the NMOS follower. The PMOS source is fixed.
        vg = -ip if device == "pmos" else ip + vo
        for node, value in zip(NODES, (load, vo, 0.5 * vo, vg, ip)):
            waves[node].append((t, value))
    return waves


def anchors(single):
    # Pass FET, EA input edge, divider, capacitor, load, OUT, rail, EA center, ground.
    return (
        (59, 110, 165, 194, 238, 246, 48, 119, 162)
        if single
        else (101, 163, 244, 320, 403, 486, 55, 137, 186)
    )


def ldo_spec(device="pmos", single=False):
    if device not in DEVICES:
        raise ValueError("choose pmos or nmos")
    p, e, d, c, load_x, o, y, a, b = anchors(single)
    pm = device == "pmos"
    t = a - 9
    r1 = (y + t) // 2
    r2 = (t + b) // 2
    g = (y + b) // 2
    pins = {}
    expected = {}

    def pin(key, x, y, net):
        pins[key] = [x, y]
        expected[key] = net

    pin("VIN", 12, y, "in")
    pin("MP.S" if pm else "MN.D", p - 8, y, "in")
    pin("MP.D" if pm else "MN.S", p + 8, y, "out")
    pin("MP.G" if pm else "MN.G", p, y + 15, "gate")
    pin("VOUT", o, y, "out")
    pin("EA.OUT", e - 34, a, "gate")
    pin("EA.+" if pm else "EA.-", e, t, "fb")
    pin("EA.-" if pm else "EA.+", e, a + 9, "ref")
    pin("VREF", e + (25 if single else 39), a + 9, "ref")
    for i, j, u, v in [(1, r1, "out", "fb"), (2, r2, "fb", "gd")]:
        pin(f"R{i}.A", d, j - 13, u)
        pin(f"R{i}.B", d, j + 13, v)
    for x, n, half, net in [(c, "COUT", 3, "gc"), (load_x, "ILOAD", 10, "gl")]:
        pin(n + ".A", x, g - half, "out")
        pin(n + ".B", x, g + half, net)
        pin(net, x, b, net)
    pin("gd", d, b, "gd")
    wires = []

    def link(*nodes):
        wires.append([list(n) for n in nodes])

    link((12, y), (p - 8, y))
    link((p + 8, y), (o, y))
    link((p, y + 15), (p, a), (e - 34, a))
    link((e, t), (d, t))
    link((e, a + 9), pins["VREF"])
    link((d, y), (d, r1 - 13))
    link((d, r1 + 13), (d, r2 - 13))
    link((d, r2 + 13), (d, b))
    for x, m in ((c, 3), (load_x, 10)):
        link((x, y), (x, g - m))
        link((x, g + m), (x, b))
    spec = dict(
        pins=pins, expected=expected, wires=wires, dots=[[d, y], [c, y], [load_x, y], [d, t]]
    )
    errors = audit(spec)
    if errors:
        raise ValueError(errors)
    return spec


def ldo_nodes(event="pulse", device="pmos", nodes=None, single=False, flow=True):
    """Select polarity, disturbance, trace subset and one- or two-column placement."""
    spec = ldo_spec(device, single)
    pm = device == "pmos"
    enabled = set(NODES if nodes is None else nodes)
    if enabled - set(NODES):
        raise ValueError("unknown node in " + str(sorted(enabled - set(NODES))))
    traces = transient(event, device)
    p, e, d, c, load_x, o, y, a, b = anchors(single)
    g = (y + b) // 2
    t = a - 9
    prs, root = canvas(b + 14, 252 if single else 504)
    wires = group(root, "Conductors")
    for route in spec["wires"]:
        for start, stop in zip(route, route[1:]):
            line(wires, start, stop)
    for u, v in spec["dots"]:
        dot(wires, u, v)
    main = group(root, "Pass device and error amplifier")
    terminals = fet(main, p, y, pm, 1, True)
    inputs = amp(main, e, a, -1, pm, "EA")
    for prefix, ports in [(("MP" if pm else "MN"), terminals), ("EA", inputs)]:
        for port, xy in ports.items():
            if list(xy) != spec["pins"][prefix + "." + port.upper()]:
                raise ValueError("schematic symbol orientation differs from the pin map")
    for name, x, yy, suffix in [
        ("VIN", 12, y, "IN"),
        ("VOUT", o, y, "OUT"),
        ("VREF", spec["pins"]["VREF"][0], a + 9, "REF"),
    ]:
        circle(main, x, yy)
        if name == "VOUT" and "vout" in enabled:
            label(main, x - (38 if single else 47), yy - 10, sub("V", suffix), BLUE)
        else:
            label(
                main,
                x if name != "VOUT" else x - 4,
                yy + (10 if name == "VREF" else -10),
                sub("V", suffix),
            )
    label(main, p, y - 10, sub("M", "P" if pm else "N"))
    label(
        main,
        p - (22 if single else 38),
        a - (21 if single else 23),
        sub("V", "G"),
        BLUE if "vg" in enabled else INK,
    )
    label(main, (e + d) / 2, t - 17, sub("V", "FB"), BLUE if "vfb" in enabled else INK)
    stage = group(root, "Divider, output capacitor and load")
    for j, yy in enumerate(((y + t) // 2, (t + b) // 2), 1):
        resistor(stage, d, yy)
        label(stage, d + 12, yy, sub("R", str(j)))
    for yy in [g - 3, g + 3]:
        line(stage, (c - 5, yy), (c + 5, yy), INK, 1.35, "Plate")
    label(stage, c + (13 if single else 18), g + (14 if single else -13), sub("C", "OUT"))
    source(stage, load_x, g)
    for u in (d, c, load_x):
        ground(stage, u, b)
    if "iload" in enabled:
        label(
            stage,
            load_x + (-21 if single else 53),
            g - (27 if single else 6),
            sub("I", "LOAD"),
            ORANGE,
        )
    else:
        label(
            stage,
            load_x + (-11 if single else 23),
            g + (24 if single else 0),
            sub("I", "LOAD"),
            ORANGE,
        )
    annotate(
        stage,
        (load_x - 9 if single else load_x + 16, g - 20),
        (load_x - 9 if single else load_x + 16, g - 9),
        "current",
        ORANGE,
    )
    mid = (p + d) / 2
    annotate(main, (mid - 10, y - 8), (mid + 20, y - 8), "current", BLUE)
    label(main, mid - 19, y - 8, sub("I", "P"), BLUE)
    if flow:
        loop = group(root, "Negative feedback")
        signal_path(loop, [(d - 8, y + 7), (d - 8, t - 8), (e + 4, t - 8)], BLUE)
        signal_path(loop, [(p + 8, a - 6), (p + 8, y + 21)], BLUE)
    # A free lane for each trace. No miniature trace touches a physical wire.
    layout = (
        {
            "vg": (7, 72, 43, 15),
            "ip": (90, 13, 40, 15),
            "vout": (182, 10, 52, 18),
            "vfb": (108, 73, 43, 10),
            "iload": (199, 57, 34, 12),
        }
        if single
        else {
            "vg": (16, 86, 68, 20),
            "ip": (145, 14, 64, 20),
            "vout": (402, 10, 74, 23),
            "vfb": (165, 89, 65, 12),
            "iload": (425, 86, 65, 18),
        }
    )
    marks = [edge for edge, _ in EVENTS[event]]
    for key in NODES:
        if key in enabled:
            col = ORANGE if key == "iload" else BLUE
            pulse(root, *layout[key], traces[key], col, key, baseline=0, guides=marks)
    return prs


def ldo_options(*, event="pulse", device="pmos", nodes=None, single=False, flow=True):
    """Return three layouts and their matching orthogonal wire maps."""
    selected = [k for k in NODES if nodes is None or k in nodes]
    if not selected:
        raise ValueError("the automatic node comparison needs at least one requested waveform")
    base = ldo_nodes(event, device, nodes, single, flow)
    names = {
        "iload": sub("I", "LOAD"),
        "vout": sub("V", "OUT"),
        "ip": sub("I", "P"),
        "vg": sub("V", "G"),
        "vfb": sub("V", "FB"),
    }
    data = transient(event, device)
    tags = [edge for edge, _ in EVENTS[event]]
    t0, t1 = data["iload"][0][0], data["iload"][-1][0]
    # B has one continuous time cursor for each load event. In a single column
    # the timing view goes below the circuit to keep all lettering full size.
    sync = ldo_nodes(event, device, [], True, flow)
    sync.slide_width = base.slide_width
    q = group(sync.slides[0].shapes, "Time-aligned responses")
    n = len(selected)
    x = 46 if single else 300
    right = 244 if single else 493
    top = 194 if single else 28
    spacing = 29 if single else min(42, 150 / n)
    height = spacing * 0.58
    bottom = top + spacing * (n - 1) + height
    sync.slide_height = unit(max(176, bottom + 27))
    title = {"apply": "Load increase", "release": "Load release", "pulse": "Load pulse"}[event]
    label(q, (x + right) / 2, top - 15, title, size=8.4)
    for t in tags:
        v = x + (right - x) * (t - t0) / (t1 - t0)
        dashed(q, (v, top - 5), (v, bottom + 5), INK, 0.49)
    for i, k in enumerate(selected):
        y = top + spacing * i
        color = ORANGE if k == "iload" else BLUE
        label(q, x - 22, y + height / 2, names[k], color)
        pulse(q, x, y, right - x, height, data[k], color, k, baseline=0)
    annotate(q, (x, bottom + 9), (right, bottom + 9), "flow")
    label(q, (x + right) / 2, bottom + 18, "Time")
    # C preserves the unscaled, wide circuit and puts named responses in
    # physical cause-and-effect order. No channels are inferred or added.
    row = ldo_nodes(event, device, [], single, flow)
    q = group(row.slides[0].shapes, "Sequence of node responses")
    w = 252 if single else 504
    start = row.slide_height / unit(1)
    row.slide_height = unit(start + 54)
    line(q, (8, start), (w - 8, start), GRID, 0.64, "Divider")
    pitch = (w - 8) / n
    span = min(80, pitch - (13 if single else 21))
    for i, k in enumerate(selected):
        cx = 4 + pitch * (i + 0.5)
        color = ORANGE if k == "iload" else BLUE
        label(q, cx, start + 12, names[k], color)
        pulse(q, cx - span / 2, start + 22, span, 20, data[k], color, k, baseline=0, guides=tags)
        if i and flow:
            mid = 4 + pitch * i
            annotate(q, (mid - 5, start + 12), (mid + 5, start + 12), "flow")
    maps = [ldo_spec(device, c) for c in [single, True, single]]
    return [
        ("Responses at the nodes", base),
        ("Shared time axis", sync),
        ("Signal sequence", row),
    ], maps
