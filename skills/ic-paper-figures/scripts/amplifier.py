"""Fully differential folded cascode with a resistive-capacitive CM sensor.

The left input is noninverting with respect to VO+ minus VO-. Matched sensor
branches drive M12. A positive common-mode error raises VFB, increasing the
current sunk by M9 and M10. The example describes topology, not loop stability.
"""

from check_wiring import audit
from symbols import (
    BLUE,
    INK,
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
    sub,
)

# x, y, gate side, p-channel, drain, gate, source. Distinct ground labels
# denote isolated drawn islands of the same global ground. Remote terminals
# are paired by their printed names rather than connected by long wires.
DEVICES = {
    1: (112, 147, -1, False, "x1", "ip", "tail"),
    2: (190, 147, 1, False, "x2", "im", "tail"),
    3: (56, 38, 1, True, "x1", "bp", "dd"),
    4: (246, 38, -1, True, "x2", "bp", "dd"),
    5: (56, 85, -1, True, "om", "cp1", "x1"),
    6: (246, 85, 1, True, "op", "cp2", "x2"),
    7: (56, 147, -1, False, "om", "cn1", "n1"),
    8: (246, 147, 1, False, "op", "cn2", "n2"),
    9: (56, 200, 1, False, "n1", "fb1", "g1"),
    10: (246, 200, -1, False, "n2", "fb2", "g2"),
    11: (151, 200, -1, False, "tail", "bn", "gt"),
    12: (364, 173, -1, False, "diode", "vs", "te"),
    13: (448, 173, 1, False, "fb", "ref", "te"),
    14: (364, 121, 1, True, "diode", "diode", "dde"),
    15: (448, 121, -1, True, "fb", "diode", "dde"),
    16: (406, 214, -1, False, "te", "bne", "ge"),
}


def amplifier_spec():
    """Build and check the physical pin map of each drawn conductor island."""
    pins = {}
    expected = {}
    wires = []
    dots = []
    rails = []

    def pin(k, xy, n):
        pins[k] = list(xy)
        expected[k] = n

    def wire(*xy):
        wires.append([list(p) for p in xy])

    for i, (x, y, side, p, drain, gate, source) in DEVICES.items():
        s = -1 if p else 1
        pin(f"M{i}.G", (x + side * 15, y), gate)
        pin(f"M{i}.D", (x, y - s * 8), drain)
        pin(f"M{i}.S", (x, y + s * 8), source)

    for x0, x1, y, net in [(56, 246, 17, "dd"), (364, 448, 102, "dde")]:
        pin(net + ".L", (x0 - 5, y), net)
        pin(net + ".R", (x1 + 5, y), net)
        wire((x0 - 5, y), (x1 + 5, y))
        rails.append(wires[-1])
        dots.extend([[x0, y], [x1, y]])

    # Folded signal path, including both independent external load capacitors.
    for k, t in enumerate((-1, 1), 1):
        x = 151 + t * 95
        u = 151 + t * 39
        o = 151 + t * 134
        wire((x, 17), (x, 30))
        wire((x, 46), (x, 77))
        wire((x, 62), (u, 62), (u, 139))
        wire((x, 93), (x, 139))
        wire((x, 155), (x, 192))
        wire((x, 208), (x, 227))
        pin("G" + str(k), (x, 227), "g" + str(k))
        wire((x, 116), (x + t * 48, 116))
        output = "om" if k == 1 else "op"
        pin("O" + str(k), (x + t * 48, 116), output)
        pin(f"CL{k}.H", (o, 151), output)
        pin(f"CL{k}.L", (o, 157), "gl" + str(k))
        pin("GL" + str(k), (o, 176), "gl" + str(k))
        wire((o, 116), (o, 151))
        wire((o, 157), (o, 176))
        dots.extend([[x, 62], [x, 116], [o, 116]])
        for name, j, a, b, y, n in [
            ("input", k, u + 15 * t, u + 33 * t, 147, "ip" if k == 1 else "im"),
            ("cp", k, x + 15 * t, x + 28 * t, 85, "cp" + str(k)),
            ("cn", k, x + 15 * t, x + 28 * t, 147, "cn" + str(k)),
            ("fb", k, x - 15 * t, x - 36 * t, 200, "fb" + str(k)),
        ]:
            pin(name + str(j), (b, y), n)
            wire((a, y), (b, y))
    wire((71, 38), (231, 38))
    wire((151, 38), (151, 29))
    pin("BP", (151, 29), "bp")
    dots.append([151, 38])
    wire((112, 155), (112, 174), (190, 174), (190, 155))
    dots.append([151, 174])
    wire((151, 174), (151, 192))
    wire((151, 208), (151, 227))
    pin("GT", (151, 227), "gt")
    wire((136, 200), (118, 200))
    pin("BN", (118, 200), "bn")

    # Each branch of the detector is a parallel R-C element.
    for k, t in enumerate((-1, 1), 1):
        a, b = 406 + t * 65, 406 + t * 13
        x = 406 + t * 39
        port = 406 + t * 84
        net = "sense" + str(k)
        pin("out" + str(k), (port, 51), net)
        pin(f"RS{k}.A", (x + t * 13, 51), net)
        pin(f"RS{k}.B", (x - t * 13, 51), "sense")
        pin(f"CS{k}.A", (x + t * 3, 28), net)
        pin(f"CS{k}.B", (x - t * 3, 28), "sense")
        wire((port, 51), (x + t * 13, 51))
        wire((a, 51), (a, 28), (x + t * 3, 28))
        wire((b, 51), (b, 28), (x - t * 3, 28))
        dots.extend([[a, 51], [b, 51]])
    wire((380, 51), (432, 51))
    wire((406, 51), (406, 66))
    pin("VS", (406, 66), "sense")
    dots.append([406, 51])

    # CM error amplifier. The left transistor drives the diode-connected load.
    for x in (364, 448):
        wire((x, 102), (x, 113))
        wire((x, 129), (x, 165))
    wire((379, 121), (433, 121))
    wire((364, 144), (406, 144), (406, 121))
    wire((448, 144), (488, 144))
    pin("VFB", (488, 144), "fb")
    wire((349, 173), (324, 173))
    pin("S", (324, 173), "vs")
    wire((463, 173), (488, 173))
    pin("REF", (488, 173), "ref")
    wire((364, 181), (364, 192), (448, 192), (448, 181))
    wire((406, 192), (406, 206))
    wire((406, 222), (406, 232))
    pin("GE", (406, 232), "ge")
    wire((391, 214), (367, 214))
    pin("BNE", (367, 214), "bne")
    dots.extend([[364, 144], [406, 121], [448, 144], [406, 192]])
    spec = dict(expected=expected, pins=pins, dots=dots, wires=wires, rails=rails)
    errors = audit(spec)
    if errors:
        raise ValueError(errors)
    return spec


def amplifier():
    spec = amplifier_spec()
    prs, g = canvas(259)
    core = group(g, "Differential folded cascode")
    sense = group(g, "Matched R-C sensor")
    ea = group(g, "Common-mode error amplifier")
    for i, (x, y, side, p, *_) in DEVICES.items():
        device = group(core if i < 12 else ea, f"M{i}")
        for terminal, xy in fet(device, x, y, p, side).items():
            if list(xy) != spec["pins"][f"M{i}.{terminal}"]:
                raise ValueError("Symbol and physical pin disagree")
        label(device, x - side * (13 if i < 10 else 14), y, sub("M", str(i)))

    blue_nodes = {"fb1", "fb2", "fb", "vs", "sense"}

    def panel(x, y):
        return core if x < 310 else (sense if y < 80 else ea)

    for chain in spec["wires"]:
        x, y = chain[0]
        c = BLUE if (x, y) in {(71, 200), (231, 200), (448, 144), (349, 173), (406, 51)} else INK
        for a, b in zip(chain, chain[1:]):
            line(
                panel(x, y),
                a,
                b,
                c,
                1.45 if chain in spec["rails"] else 0.75,
                "Supply rail" if chain in spec["rails"] else "Wire",
            )
    for x, y in spec["dots"]:
        dot(panel(x, y), x, y, BLUE if (x, y) in [(406, 51), (448, 144)] else INK)

    def port(key, tag, dx, dy):
        x, y = spec["pins"][key]
        c = BLUE if spec["expected"][key] in blue_nodes else INK
        q = panel(x, y)
        circle(q, x, y, color=c)
        label(q, x + dx, y + dy, sub("V", tag), c)

    label(core, 151, 8, sub("V", "DD"))
    port("BP", "BP", 14, 0)
    port("BN", "BN", 0, -10)
    port("VS", "S", 13, 0)
    port("VFB", "FB", 0, -10)
    port("S", "S", 0, -10)
    port("REF", "REF", 0, -10)
    port("BNE", "BN", 0, -10)
    label(ea, 406, 93, sub("V", "DD"))
    for k, t in enumerate((-1, 1), 1):
        s = str(k)
        sign = "−" if k == 1 else "+"
        port("O" + s, "O" + sign, -4 * t, -10)
        port("out" + s, "O" + sign, 0, -10)
        port("input" + s, "IN" + ("+" if k == 1 else "−"), -4 * t, -10)
        port("cp" + s, "CP", 0, -10)
        port("cn" + s, "CN", 0, -10)
        port("fb" + s, "FB", 0, -10)
        x = 151 + t * 134
        for y in [151, 157]:
            line(core, (x - 5, y), (x + 5, y), INK, 1.35, "Load plate")
        label(core, x - 12 * t, 160, sub("C", "L"))
        for xx, yy in [(x, 176), (151 + t * 95, 227)]:
            ground(core, xx, yy)
        u = 151 + t * 39
        label(core, u + 11 * t, 53, sub("V", "X" + s))
        annotate(core, (u - 8 * t, 77), (u - 8 * t, 111), "current")
        label(core, u - 18 * t, 94, sub("I", s))
        x = 406 + t * 39
        resistor(sense, x, 51, False)
        for xx in [x - 3, x + 3]:
            line(sense, (xx, 23), (xx, 33), INK, 1.35, "Detector plate")
        label(sense, x, 15, sub("C", "S"))
        label(sense, x, 62, sub("R", "S"))
    ground(core, 151, 227)
    ground(ea, 406, 232)
    label(
        sense,
        406,
        79,
        [*sub("(b)  V", "S"), *sub(" = (V", "O+"), *sub(" + V", "O−"), (") / 2", False)],
        size=8.5,
    )
    label(core, 151, 250, "(a)  Fully differential folded-cascode OTA", size=8.5)
    label(ea, 406, 250, "(c)  Common-mode feedback amplifier", size=8.5)
    return prs
