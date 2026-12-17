"""Bounded topology recognition for tested publication layouts, independent of instance IDs."""

from collections import Counter


def _match(devices, roles, required=None):
    """Match every non-stimulus terminal bijectively, including all body connections."""
    refs = {k: d for k, d in devices.items() if d["kind"] != "V"}
    if Counter(d["kind"] for d in refs.values()) != Counter(v[0] for v in roles.values()):
        return None
    table = list(roles.items())

    def visit(i, parts, nets):
        if i == len(table):
            return parts, nets
        role, (kind, terms) = table[i]
        for key, item in refs.items():
            if key in parts.values() or item["kind"] != kind:
                continue
            new = nets.copy()
            for signal, node in zip(terms.split(), item["pins"].values()):
                if signal in new and new[signal] != node:
                    break
                if signal not in new and node in new.values():
                    break
                new[signal] = node
            else:
                result = visit(i + 1, {**parts, role: key}, new)
                if result:
                    return result
        return None

    return visit(0, {}, {"0": "0", **(required or {})})


def _prepare(devices, parts, nets, layout, external):
    sources = sorted(set(devices) - set(parts.values()))
    available = {nets[k] for k in external}
    for key in sources:
        pins = devices[key]["pins"]
        if devices[key]["kind"] != "V" or pins["P"] not in available or pins["N"] != "0":
            raise ValueError(f"{key}: supply a reviewed map for this stimulus")
    return dict(
        layout=layout,
        omit=sources,
        devices={},
        labels={},
        routes=[],
        rails=[],
        ports=[],
        grounds=[],
        tags=[],
        highlight=[],
        offsets={},
    )


def _ring(devices, count):
    roles = {}
    for i in range(count):
        roles[f"p{i}"] = ("pmos", f"y{i} y{(i - 1) % count} dd dd")
        roles[f"n{i}"] = ("nmos", f"y{i} y{(i - 1) % count} 0 0")
        roles[f"c{i}"] = ("C", f"y{i} 0")
    match = _match(devices, roles)
    if not match:
        return
    parts, nets = match
    view = _prepare(devices, parts, nets, "loaded CMOS ring", ["dd"])
    x0, pitch = (45, 78) if count == 3 else (57, 94)
    width = 252 if count == 3 else 504
    view["size"] = [width, 153]
    view["labels"][nets["dd"]] = "V_DD"
    view["rails"].append([nets["dd"], x0 - 5, x0 + (count - 1) * pitch + 5, 17])
    for i in range(count):
        x = x0 + i * pitch
        p, n, c = [parts[f"{role}{i}"] for role in "pnc"]
        y = nets[f"y{i}"]
        view["devices"].update({p: [x, 41, -1], n: [x, 103, -1], c: [x + 31, 103, "v"]})
        view["labels"][y] = "V_" + y.upper().replace("_", "")
        view["tags"].append([y, x + 15, 62])
        view["grounds"].extend([[x, 123], [x + 31, 123]])
        view["routes"].extend(
            [
                [[x, 17], p + ".S"],
                [p + ".D", n + ".D"],
                [n + ".S", [x, 123]],
                [p + ".G", [x - 26, 41], [x - 26, 103], n + ".G"],
                [[x + 31, 72], c + ".A"],
                [c + ".B", [x + 31, 123]],
            ]
        )
        if i < count - 1:
            view["routes"].append([[x, 72], [x + pitch - 26, 72]])
        else:
            view["highlight"].append(y)
            view["routes"].append(
                [[x, 72], [width - 8, 72], [width - 8, 143], [8, 143], [8, 72], [x0 - 26, 72]]
            )
    return view


def _amp(devices, topology):
    base = {
        "p1": ("pmos", "l l dd dd"),
        "p2": ("pmos", "x l dd dd"),
        "n1": ("nmos", "l a tail 0"),
        "n2": ("nmos", "x b tail 0"),
        "nt": ("nmos", "tail bias 0 0"),
    }
    if topology != "pair":
        base.update(nb=("nmos", "bias bias 0 0"), ib=("I", "dd bias"), po=("pmos", "out x dd dd"))
    if topology == "miller":
        base.update(no=("nmos", "out bias 0 0"), cc=("C", "x out"), cl=("C", "out 0"))
    if topology == "ldo":
        base.update(
            rt=("R", "out a"),
            rb=("R", "a 0"),
            re=("R", "out cap"),
            cl=("C", "cap 0"),
            sense=("V", "out z"),
            load=("I", "z 0"),
        )
        # Keep the zero-volt current probe on the drawing as an explicit source.
        probe = [key for key, d in devices.items() if d["kind"] == "V" and d["pins"]["N"] != "0"]
        if len(probe) != 1:
            return
        base["sense"] = ("probe", "out z")
        devices = {**devices, probe[0]: dict(devices[probe[0]], kind="probe")}
    match = _match(devices, base)
    if not match:
        return
    p, n = match
    external = {"pair": ["dd", "a", "b", "bias"], "miller": ["dd", "a", "b"], "ldo": ["dd", "b"]}
    v = _prepare(devices, p, n, topology, external[topology])
    v["size"] = [504 if topology == "ldo" else 252, 191]
    x1, x2 = (72, 180) if topology == "pair" else (72, 128)
    tail = (x1 + x2) // 2
    mos = v["devices"]
    routes = v["routes"]
    names = v["labels"]
    mos.update(
        {
            p["p1"]: [x1, 40, 1],
            p["p2"]: [x2, 40, -1],
            p["n1"]: [x1, 107, -1],
            p["n2"]: [x2, 107, 1],
            p["nt"]: [tail, 155, -1],
        }
    )
    routes.extend(
        [
            [[x1, 17], p["p1"] + ".S"],
            [[x2, 17], p["p2"] + ".S"],
            [p["p1"] + ".G", p["p2"] + ".G"],
            [[x1, 62], [tail, 62], [tail, 40]],
            [p["p1"] + ".D", p["n1"] + ".D"],
            [p["p2"] + ".D", p["n2"] + ".D"],
            [p["n1"] + ".S", [x1, 130], [x2, 130], p["n2"] + ".S"],
            [[tail, 130], p["nt"] + ".D"],
            [p["nt"] + ".S", [tail, 177]],
            [p["n1"] + ".G", [x1 - 30, 107]],
            [p["n2"] + ".G", [x2 + 30, 107]],
        ]
    )
    names.update({n["dd"]: "V_DD", n["bias"]: "V_B", n["x"]: "V_X"})
    if topology == "ldo":
        names.update({n["a"]: "V_FB", n["b"]: "V_REF", n["x"]: "V_G"})
    elif topology == "miller":
        names.update({n["a"]: "V_IN−", n["b"]: "V_IN+"})
    else:
        names.update({n["a"]: "V_IN+", n["b"]: "V_IN−", n["x"]: "V_O"})
    v["ports"].extend([[n["a"], x1 - 30, 107, 0, -10], [n["b"], x2 + 30, 107, 0, -10]])
    v["grounds"].append([tail, 177])
    v["highlight"].append(n["x"])
    if topology == "pair":
        v["rails"].append([n["dd"], x1 - 5, x2 + 5, 17])
        v["ports"].extend([[n["bias"], tail - 35, 155, 0, -10], [n["x"], x2 + 44, 73, 0, -10]])
        routes.extend([[p["nt"] + ".G", [tail - 35, 155]], [[x2, 73], [x2 + 44, 73]]])
        return v
    xo = 198 if topology == "miller" else 221
    v["rails"].append([n["dd"], 20, xo + 5, 17])
    v["grounds"].append([25, 177])
    mos.update({p["ib"]: [25, 63], p["nb"]: [25, 155, 1], p["po"]: [xo, 65, -1]})
    routes.extend(
        [
            [[25, 17], p["ib"] + ".P"],
            [p["ib"] + ".N", p["nb"] + ".D"],
            [p["nb"] + ".S", [25, 177]],
            [p["nb"] + ".G", p["nt"] + ".G"],
            [[25, 129], [49, 129], [49, 155]],
            [[x2, 65], p["po"] + ".G"],
            [[xo, 17], p["po"] + ".S"],
        ]
    )
    names[n["out"]] = "V_O"
    v["offsets"][p["nb"]] = [-13, 0]
    v["tags"].append([n["x"], 145, 55])
    if topology == "miller":
        mos.update({p["no"]: [xo, 155, -1], p["cc"]: [168, 86, "h"], p["cl"]: [224, 122, "v"]})
        v["grounds"].extend([[xo, 177], [224, 145]])
        v["ports"].extend(
            [
                [n["bias"], 68, 141, 12, 0],
                [n["bias"], 159, 155, 0, -10],
                [n["out"], 240, 86, 0, -10],
            ]
        )
        # Terminate two distinct bias islands at matching ports.
        routes.remove([p["nb"] + ".G", p["nt"] + ".G"])
        routes.extend(
            [
                [p["nb"] + ".G", p["nt"] + ".G"],
                [[68, 155], [68, 141]],
                [p["no"] + ".G", [159, 155]],
                [p["po"] + ".D", p["no"] + ".D"],
                [p["no"] + ".S", [xo, 177]],
                [[x2, 86], p["cc"] + ".A"],
                [p["cc"] + ".B", [xo, 86], [240, 86]],
                [[224, 86], p["cl"] + ".A"],
                [p["cl"] + ".B", [224, 145]],
            ]
        )
        v["offsets"][p["cc"]] = [0, -12]
    else:
        _ldo(v, p, n, xo)
    return v


def _ldo(v, p, n, xo):
    v["devices"].update(
        {
            p["rt"]: [270, 105, "v"],
            p["rb"]: [270, 153, "v"],
            p["re"]: [338, 105, "v"],
            p["cl"]: [338, 153, "v"],
            p["sense"]: [412, 105],
            p["load"]: [412, 153],
        }
    )
    v["ports"].extend([[n["out"], 482, 82, 0, -10], [n["a"], 229, 129, 0, -10]])
    v["grounds"].extend([[270, 177], [338, 177], [412, 177]])
    v["tags"].append([n["bias"], 65, 145])
    v["highlight"].append(n["a"])
    v["routes"].extend(
        [
            [p["po"] + ".D", [xo, 82], [482, 82]],
            [[270, 82], p["rt"] + ".A"],
            [p["rt"] + ".B", p["rb"] + ".A"],
            [[270, 129], [229, 129]],
            [p["rb"] + ".B", [270, 177]],
            [[338, 82], p["re"] + ".A"],
            [p["re"] + ".B", p["cl"] + ".A"],
            [p["cl"] + ".B", [338, 177]],
            [[412, 82], p["sense"] + ".P"],
            [p["sense"] + ".N", p["load"] + ".P"],
            [p["load"] + ".N", [412, 177]],
        ]
    )
    v["probe"] = [p["sense"]]
    v["offsets"].update(
        {
            p["sense"]: [27, -5],
            p["load"]: [27, 0],
            p["rt"]: [19, 0],
            p["rb"]: [19, 0],
            p["re"]: [19, 0],
        }
    )


def automatic(devices):
    for topology in ("pair", "miller", "ldo"):
        layout = _amp(devices, topology)
        if layout:
            return layout
    sha = _track_hold(devices)
    if sha:
        return sha
    for count in (3, 5):
        layout = _ring(devices, count)
        if layout:
            return layout
    raise ValueError("no automatic topology match, provide an explicit reviewed --map")


def _track_hold(devices):
    # Pin identity is needed for phase and sign. Do not infer it from suffix order.
    pattern = {"it": ("I", "dd bias"), "nb": ("nmos", "bias bias 0 0")}
    for k in "pn":
        pattern.update(
            {
                k + "sn": ("nmos", f"h{k} track i{k} 0"),
                k + "sp": ("pmos", f"h{k} hold i{k} dd"),
                k + "ch": ("C", f"h{k} 0"),
                k + "n2": ("nmos", f"x{k} h{k} t{k} 0"),
                k + "n1": ("nmos", f"l{k} o{k} t{k} 0"),
                k + "p1": ("pmos", f"l{k} l{k} dd dd"),
                k + "p2": ("pmos", f"x{k} l{k} dd dd"),
                k + "nt": ("nmos", f"t{k} bias 0 0"),
                k + "po": ("pmos", f"o{k} x{k} dd dd"),
                k + "no": ("nmos", f"o{k} bias 0 0"),
                k + "cc": ("C", f"x{k} o{k}"),
                k + "cl": ("C", f"o{k} 0"),
            }
        )
    match = _match(devices, pattern, {"ip": "inp", "in": "inm", "track": "track", "hold": "hold"})
    if not match:
        return
    parts, nets = match
    v = _prepare(
        devices, parts, nets, "differential track and hold", ["dd", "ip", "in", "track", "hold"]
    )
    v["size"] = [504, 278]
    v["labels"].update(
        {nets["dd"]: "V_DD", nets["bias"]: "V_B", nets["track"]: "Φ_T", nets["hold"]: "Φ_H"}
    )
    v["rails"].append([nets["dd"], 40, 464, 91])
    v["switches"] = []
    v["flipped"] = [1]
    v["devices"].update({parts["it"]: [252, 133], parts["nb"]: [252, 230, -1]})
    v["grounds"].append([252, 253])
    v["routes"].extend(
        [
            [[252, 91], parts["it"] + ".P"],
            [parts["it"] + ".N", parts["nb"] + ".D"],
            [[252, 203], [226, 203], [226, 230], parts["nb"] + ".G"],
            [[252, 184], [230, 184]],
            [parts["nb"] + ".S", [252, 253]],
        ]
    )
    v["ports"].append([nets["bias"], 230, 184, 0, -10])
    for i, k in enumerate("pn"):

        def x(u):
            return u if k == "p" else 504 - u

        def xy(u, y):
            return [x(u), y]

        side = 1 if k == "p" else -1
        a = {role[1:]: key for role, key in parts.items() if role[0] == k}
        tag = "+" if k == "p" else "−"
        inp, h, out, first = [nets[role + k] for role in "ihox"]
        v["labels"].update(
            {inp: "V_IN" + tag, h: "V_H" + tag, out: "V_O" + tag, first: "V_X" + tag}
        )
        v["highlight"].append(h)
        v["switches"].append([a["sn"], a["sp"], x(96), 37])
        s = f"@tg{i}."
        v["ports"].extend(
            [
                [inp, x(22), 37, 0, -10],
                [h, x(208), 37, 0, -10],
                [nets["track"], x(96), 9, 14 * side, 0],
                [nets["hold"], x(96), 65, 14 * side, 0],
                [h, x(77), 182, 0, -10],
                [out, x(10), 158, 4 * side, -10],
                [nets["bias"], x(107), 218, 13 * side, 0],
            ]
        )
        v["devices"].update(
            {
                a["ch"]: [x(164), 51, "v"],
                a["cl"]: [x(29), 185, "v"],
                a["cc"]: [x(85), 158, "-h" if k == "p" else "h"],
                a["n1"]: [x(180), 182, side],
                a["n2"]: [x(120), 182, -side],
                a["p1"]: [x(180), 114, -side],
                a["p2"]: [x(120), 114, side],
                a["nt"]: [x(150), 230, -side],
                a["po"]: [x(45), 136, side],
                a["no"]: [x(45), 230, side],
            }
        )
        v["offsets"].update({a["cc"]: [0, -12], a["ch"]: [-16 * side, 0], a["cl"]: [0, 30]})
        v["tags"].append([first, x(104), 126])
        v["grounds"].extend([xy(164, 66), xy(29, 202), xy(45, 253), xy(150, 253)])
        v["routes"].extend(
            [
                [xy(22, 37), s + "A"],
                [s + "B", xy(208, 37)],
                [s + "EN", xy(96, 9)],
                [s + "EN_BAR", xy(96, 65)],
                [xy(164, 37), a["ch"] + ".A"],
                [a["ch"] + ".B", xy(164, 66)],
                [xy(120, 91), a["p2"] + ".S"],
                [xy(180, 91), a["p1"] + ".S"],
                [a["p1"] + ".G", a["p2"] + ".G"],
                [xy(180, 136), xy(150, 136), xy(150, 114)],
                [a["p1"] + ".D", a["n1"] + ".D"],
                [a["p2"] + ".D", a["n2"] + ".D"],
                [a["n2"] + ".G", xy(77, 182)],
                [a["n1"] + ".S", xy(180, 205), xy(120, 205), a["n2"] + ".S"],
                [xy(150, 205), a["nt"] + ".D"],
                [a["nt"] + ".S", xy(150, 253)],
                [a["nt"] + ".G", a["no"] + ".G"],
                [xy(107, 230), xy(107, 218)],
                [xy(45, 91), a["po"] + ".S"],
                [xy(120, 136), a["po"] + ".G"],
                [xy(120, 158), a["cc"] + ".A"],
                [a["cc"] + ".B", xy(45, 158), xy(10, 158)],
                [a["po"] + ".D", a["no"] + ".D"],
                [a["no"] + ".S", xy(45, 253)],
                [xy(29, 158), a["cl"] + ".A"],
                [a["cl"] + ".B", xy(29, 202)],
                [a["n1"] + ".G", xy(210, 182), xy(210, 268), xy(15, 268), xy(15, 158)],
            ]
        )
    return v
