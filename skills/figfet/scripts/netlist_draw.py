"""Materialize a reviewed view with independent device-pin data and native conductors."""

from collections import defaultdict
from check_wiring import audit, point
from panels import _leaves, _regroup
from symbols import (
    BLUE,
    INK,
    RED,
    bjt,
    block,
    canvas,
    cap,
    circle,
    coil,
    dot,
    fet,
    finish_deck,
    ground,
    group,
    label,
    line,
    resistor,
    source,
    sub,
    tg,
)


def _tag(name):
    head, _, suffix = name.partition("_")
    return sub(head, suffix) if suffix else name


def _stamp(g, dev, pose, text, dxdy):
    """A pose contains geometry only. Terminal names and polarities come from the import."""
    x, y, *args = pose
    kind = dev["kind"]
    if kind == "cell":
        # Each formal pin has one edge anchor. The box creates no internal short.
        width, height, left, right = args
        if set(left + right) != set(dev["pins"]) or len(left + right) != len(dev["pins"]):
            raise ValueError(f"{dev['id']}: list every formal exactly once")
        if width < 58 or height < 15 * max(len(left), len(right)):
            raise ValueError(f"{dev['id']}: allow separate space for each port")
        block(g, x, y, width, height)
        pins = {}
        for side, terms in ((1, left), (-1, right)):
            edge = x if side == 1 else x + width
            for i, term in enumerate(terms):
                row = y + round((i + 0.5) * height / len(terms))
                pins[term] = edge, row
                label(g, edge + side * (5 + 2 * len(term)), row, _tag(term))
        label(g, x + width / 2, y + height / 2, _tag(text))
        return pins
    if kind in ("nmos", "pmos"):
        (side,) = args
        pins = fet(g, x, y, kind == "pmos", side)
        offset = (-side * 13, 0)
    elif kind in ("npn", "pnp"):
        pins = bjt(g, x, y, kind == "pnp")
        offset = (12, 0)
    elif kind in ("I", "V"):
        source(g, x, y, voltage=kind == "V")
        pins = {"P": (x, y - 10), "N": (x, y + 10)}
        offset = (18, 0)
    elif kind in ("R", "C", "L"):
        (orient,) = args
        if orient not in ("h", "v", "-h", "-v"):
            raise ValueError("choose h, v, -h or -v")
        vertical = orient.endswith("v")
        if kind == "R":
            resistor(g, x, y, vertical)
            length = 13
        elif kind == "L":
            if vertical:
                raise ValueError("inductor needs horizontal placement")
            coil(g, x, y)
            length = 16
        else:
            length = 3
            # Keep the integer routing pins while using the catalog plates.
            cap(g, x, y, vertical)
            for sign in (-1, 1):
                a, b = sign * 2.6, sign * length
                pin = (x, y + b) if vertical else (x + b, y)
                plate = (x, y + a) if vertical else (x + a, y)
                line(g, pin, plate, INK, 0.75, "Capacitor lead")
        d = length * (-1 if orient.startswith("-") else 1)
        u, v = (0, d) if vertical else (d, 0)
        pins = {"A": (x - u, y - v), "B": (x + u, y + v)}
        offset = (13, 0) if vertical else (0, -10)
    else:
        raise ValueError(f"{dev['id']}: expand this instance or resolve its device type")
    dx, dy = dxdy if dxdy is not None else offset
    label(g, x + dx, y + dy, _tag(text))
    return pins


def _partition(pins, nets, aliases, segments):
    """Split a source net only at explicitly named ports and identical ground signs.

    This happens before check_wiring.audit. Distinct source nets never become aliases.
    Every drawn island requires a real device pin, including those using port aliases.
    """
    ends = {p for w in segments for p in w}
    if len(set(pins.values())) != len(pins):
        raise ValueError("multiple pins in one position")
    parent = list(range(len(segments)))

    def find(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    hits, dots = {}, []
    for p in sorted(ends | set(pins.values())):
        touches = [
            i for i, (a, b) in enumerate(segments) if all(a[j] <= p[j] <= b[j] for j in (0, 1))
        ]
        if not touches:
            raise ValueError(f"pin without a conductor at {p}")
        for i in touches[1:]:
            parent[find(i)] = find(touches[0])
        hits[p] = touches[0]
        if sum(1 if p in segments[i] else 2 for i in touches) + (p in pins.values()) >= 3:
            dots.append(p)

    islands = defaultdict(set)
    terminals = defaultdict(set)
    for k, p in pins.items():
        root = find(hits[p])
        terminals[root].add(k)
        islands[nets[k]].add(root)
    expected = {}
    for net, roots in islands.items():
        for root in roots:
            keys = terminals[root]
            if not keys - aliases:
                raise ValueError(f"wire without a device endpoint on {net}")
            if len(roots) > 1 and not keys & aliases:
                raise ValueError(f"open net {net}: unnamed island")
            for key in keys:
                if nets[key] != net:
                    raise ValueError(f"short on {key}: {nets[key]} and {net}")
                expected[key] = f"{root}:{net}"
    ink = {find(hits[p]): nets[k] for k, p in pins.items()}
    return expected, dots, ink, [find(i) for i in range(len(segments))]


def compose(spec, view=None):
    if spec["unresolved_directives"] or spec["opaque"]:
        raise ValueError("resolve unknown directives and opaque instances before drawing")
    if view is None:
        from netlist_layout import automatic

        view = automatic(spec["instances"])
    devices = spec["instances"]
    show = view["devices"]
    omit = set(view.get("omit", []))
    switches = view.get("switches", [])
    folded = [key for n, p, x, y in switches for key in (n, p)]
    if (
        len(set(folded)) != len(folded)
        or (set(show) | omit | set(folded)) != set(devices)
        or set(show) & omit
        or (set(show) | omit) & set(folded)
    ):
        raise ValueError("place each device once, declare any excluded test sources")
    if any(devices[k]["kind"] not in {"V", "I"} for k in omit):
        raise ValueError("only test stimulus sources may be omitted")
    width, height = view["size"]
    prs, slide = canvas(height, width)
    conductors = group(slide, "Conductors")
    pins, nets, aliases, rail_set = {}, {}, set(), set()
    names, offsets = view.get("names", {}), view.get("offsets", {})
    net_names = view.get("labels", {})
    paths = {}
    for role, value in (("highlight", BLUE), ("contrast", RED)):
        selected = view.get(role, [])
        if not isinstance(selected, list) or not all(isinstance(n, str) for n in selected):
            raise ValueError(f"{role} must be a list of net names")
        for net in selected:
            if net in paths and paths[net] != value:
                raise ValueError(f"{net} cannot be both highlight and contrast")
            paths[net] = value
    if set(names) - set(show) or set(offsets) - set(show):
        raise ValueError("names and offsets must refer to visible device IDs")
    visible = {}

    def add(k, xy, net, alias=False):
        if k in pins:
            raise ValueError(f"duplicate pin {k}")
        pins[k], nets[k] = point(xy), net
        if alias:
            aliases.add(k)

    def text(name, owner):
        key = name.replace("_", "")
        if key in visible and visible[key] != owner:
            raise ValueError(f"ambiguous label {name}")
        visible[key] = owner
        return name

    def signal(net):
        return _tag(text(net_names.get(net, net), ("net", net)))

    bodies = {}
    for key, pose in sorted(show.items()):
        dev = devices[key]
        name = key.split("/")[-1]
        title = text(
            names.get(key, name[0] + "_" + name[1:] if len(name) > 1 else name),
            ("part", key),
        )
        symbol = group(slide, key)
        anchors = _stamp(symbol, dev, pose, title, offsets.get(key))
        if key in view.get("probe", []):
            tokens = dev["card"].split()
            if dev["kind"] != "V" or len(tokens) != 4 or tokens[-1] != "0":
                raise ValueError(f"{key}: expected a literal zero-volt DC probe")
            label(symbol, pose[0] + offsets[key][0], pose[1] + 7, "0 V")
        for term, xy in anchors.items():
            sep = ":" if dev["kind"] == "cell" else "."
            add(key + sep + term, xy, dev["pins"][term])
        if dev["kind"] in ("nmos", "pmos"):
            bodies[key] = dev["pins"]["B"]
    controls = {}
    for i, (n, p, x, y) in enumerate(switches):
        ns, ps = devices[n], devices[p]
        d, b = ns["pins"], ps["pins"]
        if (
            ns["kind"] != "nmos"
            or ps["kind"] != "pmos"
            or (d["D"], d["S"]) != (b["D"], b["S"])
            or d["D"] == d["S"]
            or d["G"] == b["G"]
            or d["B"] != "0"
            or b["B"] not in {r[0] for r in view["rails"]}
        ):
            raise ValueError(
                "TG requires parallel N/P switches with separate controls and rail bodies"
            )
        name = f"@tg{i}"
        pair = group(slide, name)
        anchors = tg(pair, x, y, False)
        # Extend the 17.6 pt symbol to integral anchors without changing its shape.
        for pin, sign in (("A", -1), ("B", 1)):
            edge = x + sign * 18, y
            line(pair, anchors[pin], edge, INK, 0.75, "TG data")
            anchors[pin] = edge
        if i in view.get("flipped", []):
            anchors["A"], anchors["B"] = anchors["B"], anchors["A"]
        for pin, net in (
            ("A", d["S"]),
            ("B", d["D"]),
            ("EN", d["G"]),
            ("EN_BAR", b["G"]),
        ):
            add(name + "." + pin, anchors[pin], net)
        controls[name] = {
            "nmos": n,
            "pmos": p,
            "A": [n + ".S", p + ".S"],
            "B": [n + ".D", p + ".D"],
            "EN": n + ".G",
            "EN_BAR": p + ".G",
        }
        bodies.update({n: d["B"], p: b["B"]})
    wires = []
    rail_nets = set()
    for i, (net, x, right, y) in enumerate(view.get("rails", [])):
        add(f"@rail{i}L", (x, y), net, True)
        add(f"@rail{i}R", (right, y), net, True)
        rail_nets.add(net)
        rail_set.add(((x, y), (right, y)))
        wires.append([(x, y), (right, y)])
        label(slide, (x + right) / 2, y - 10, signal(net))
    for key, net in bodies.items():
        if net != "0" and net not in rail_nets and net != devices[key]["pins"]["S"]:
            raise ValueError(f"{key}: body tie {net} requires an explicit body symbol")
    for i, xy in enumerate(view.get("grounds", [])):
        add(f"@gnd{i}", xy, "0", True)
        ground(slide, *xy)
    for i, (net, x, y, dx, dy) in enumerate(view.get("ports", [])):
        add(f"@port{i}", (x, y), net, True)
        color = paths.get(net, INK)
        circle(slide, x, y, color=color)
        label(slide, x + dx, y + dy, signal(net), color)
    for route in view["routes"]:
        wires.append([pins[v] if isinstance(v, str) else point(v) for v in route])
    for net, x, y in view.get("tags", []):
        if net not in nets.values():
            raise ValueError(f"unknown net {net}")
        label(slide, x, y, signal(net), paths.get(net, INK))
    if set(paths) & (rail_nets | {"0"}):
        raise ValueError("keep supply rails and ground in black")
    if set(paths) - set(nets.values()) or set(net_names) - set(nets.values()):
        raise ValueError("labels and highlights must refer to visible nets")
    exposed = {nets[k] for k in aliases}
    boundary = {n for k in omit for n in devices[k]["pins"].values()} & set(nets.values())
    if boundary - exposed:
        raise ValueError(f"expose testbench boundary {sorted(boundary - exposed)}")
    segments = [tuple(sorted((a, b))) for w in wires for a, b in zip(w, w[1:])]
    if len(segments) > 1200:
        raise ValueError("use a smaller projection or split into detail panels")
    if not all(0 < x < width and 0 < y < height for s in segments for x, y in s):
        raise ValueError("wire or anchor outside the page")
    expected, dots, ink, roots = _partition(pins, nets, aliases, segments)
    mapping = dict(
        expected=expected,
        logical=nets,
        pins=pins,
        wires=wires,
        dots=dots,
        body_ties=bodies,
        transmission_gates=controls,
        omitted_sources=sorted(omit),
        view=view,
    )
    errors = audit(mapping)
    if errors:
        raise ValueError(" | ".join(errors[:5]))
    for (a, b), root in zip(segments, roots):
        rail = (a, b) in rail_set
        color = paths.get(ink[root], INK)
        line(conductors, a, b, color, 1.45 if rail else 0.75, "Conductor")
    for p in dots:
        i = next(
            i for i, (a, b) in enumerate(segments) if all(a[j] <= p[j] <= b[j] for j in (0, 1))
        )
        dot(conductors, *p, paths.get(ink[roots[i]], INK))
    # Normalize the twofold editing scale to true print size, as for panel exports.
    for obj in _leaves(slide):
        for key in ("left", "top", "width", "height"):
            setattr(obj, key, round(getattr(obj, key) / 2))
        for path, key in ((".//a:rPr[@sz]", "sz"), ("./p:spPr/a:ln[@w]", "w")):
            for el in obj._element.xpath(path):
                el.set(key, str(round(int(el.get(key)) / 2)))
    _regroup(slide)
    prs.slide_width = width * 12700
    prs.slide_height = height * 12700
    return finish_deck(prs), mapping
