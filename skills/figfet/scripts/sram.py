"""Matched 6T SRAM. One square-law model for the butterfly and bit-line waveforms.

The DC read test clamps both BL and BLB to VDD. In the pulsed read they
float after equalization. The ideal high-impedance sense amplifier observes
the differential at SE rising. A resistive driver writes a one at Q.
Body ties are implicit. Ignore body effect, leakage, overlap capacitances
and process mismatch. This is an analytical example, not a process model.
"""

from functools import lru_cache

from pptx.enum.dml import MSO_LINE_DASH_STYLE

from check_wiring import audit
from plot_grid import draw_grid, reserve
from symbols import (
    BLUE,
    INK,
    RED,
    WHITE,
    annotate,
    block,
    canvas,
    circle,
    dashed,
    dot,
    fet,
    ground,
    group,
    label,
    line,
    path,
    route,
    signal_path,
    sub,
)

# Voltage unit 1 V, current unit 100 uA, time unit CQ * VDD / I0 = 10 ps.
# Equal 1 fF storage capacitors, 10 fF per bit line. Complementary access
# nodes can exchange roles as voltages reverse during the write operation.
VT = 0.24
LAMBDA = 0.17
BETA_PD = 2.0
BETA_AX = 1.0
BETA_PU = 0.85
CBL = 10
TAU_PS = 10
HOLD = "616161"
PRE = ((0, 90), (270, 350))
WL = ((120, 250), (390, 520))
SE = ((200, 240),)
WE = ((360, 550),)


def current(g, a, b):
    """Signed unit-strength NMOS current from a to b. Mirror voltages for PMOS."""
    if a < b:
        return -current(g, b, a)
    overdrive = max(0, g - b - VT)
    vds = a - b
    v = min(vds, overdrive)
    return v * (overdrive - 0.5 * v) * (1 + LAMBDA * vds)


def _charging(g, q, wl, bl):
    return (
        BETA_PU * current(1 - g, 1 - q, 0)
        - BETA_PD * current(g, q, 0)
        + BETA_AX * current(wl, bl, q)
    )


def vtc(vin, read=False):
    """Inverter transfer with WL low (hold), or WL and bit line high (read)."""
    low, high = 0.0, 1.0
    for _ in range(48):
        v = (low + high) / 2
        if _charging(vin, v, int(read), 1) > 0:
            low = v
        else:
            high = v
    return (low + high) / 2


@lru_cache(maxsize=2)
def margin_square(read=False):
    """Return lower left x, y and side of the largest upper-lobe square.

    Because the two inverters match, reflection about y = x gives the
    other lobe. Monotone VTCs constrain opposite corners: (F(u),u) and
    (x,F(x)). At the optimum x - F(u) = F(x) - u. First bracket the peak
    over the lobe, then refine both the diagonal position and the width.
    """

    def diagonal(x):
        y = vtc(x, read)
        low, high = x, 1.0
        for _ in range(32):
            u = (low + high) / 2
            if u - vtc(u, read) > y - x:
                high = u
            else:
                low = u
        return vtc(u, read), u, x - vtc(u, read)

    grid = [j / 64 for j in range(65) if j / 64 < vtc(j / 64, read)]
    peak = max(grid, key=lambda x: diagonal(x)[2])
    low, high = peak - 1 / 64, peak + 1 / 64
    for _ in range(30):
        d = (high - low) / 3
        if diagonal(low + d)[2] > diagonal(high - d)[2]:
            high -= d
        else:
            low += d
    return diagonal((low + high) / 2)


def active(t, intervals):
    return any(a <= t < b for a, b in intervals)


def trajectory(steps=5):
    """Euler integration. Return a (t_ps, Q, QB, BL, BLB) tuple per picosecond."""
    q, qb, bl, blb = 0.0, 1.0, 0.0, 1.0
    dt = 1 / (steps * TAU_PS)
    data = []
    for i in range(600 * steps + 1):
        t = i // steps
        if i % steps == 0:
            data.append((t, q, qb, bl, blb))
        sel, pc, wr = active(t, WL), active(t, PRE), active(t, WE)
        eq = 5 * current(pc, 1 - bl, 1 - blb)
        il = 12 * current(pc, 1 - bl, 0) + eq - BETA_AX * current(sel, bl, q)
        ir = 12 * current(pc, 1 - blb, 0) - eq - BETA_AX * current(sel, blb, qb)
        if wr:
            il += 18 * (1 - bl)
            ir -= 18 * blb
        q, qb = q + dt * _charging(qb, q, sel, bl), qb + dt * _charging(q, qb, sel, blb)
        bl, blb = bl + dt * il / CBL, blb + dt * ir / CBL
    return data


def _pre(g, x, y):
    label(g, x, y, "PRE")
    line(g, (x - 8, y - 4.4), (x + 8, y - 4.4), INK, 0.62, "Active low")


def _cell(root):
    """Construct the drawing and check all 27 MOS pins against the intended nets."""
    g = group(root, "Column with three precharge devices and a selected cell")
    pins, expected, dots = {}, {}, []

    def device(key, x, y, pm, side, gate, source, drain, horiz=False, flip=False):
        p = fet(group(g, key), x, y, pm, side, horiz, reverse=flip)
        for terminal, net in zip("GSD", (gate, source, drain)):
            pins[key + "." + terminal] = p[terminal]
            expected[key + "." + terminal] = net
        return p

    def terminal(name, point, net):
        pins[name] = point
        expected[name] = net
        return point

    wires = []
    rails = []

    def wire(*pts):
        wires.append(pts)
        route(g, pts)

    def rail(x1, x2, y, name):
        a = terminal(name + "L", (x1 - 6, y), name)
        b = terminal(name + "R", (x2 + 6, y), name)
        wires.append([a, b])
        rails.append([a, b])
        line(g, a, b, INK, 1.45, "Supply rail")
        dots.extend([(x1, y), (x2, y)])
        label(g, (x1 + x2) / 2, y - 7, sub("V", "DD"))

    rail(21, 247, 14, "supply")
    rail(94, 174, 94, "cell_supply")
    eq = device("Equalizer", 134, 61, True, -1, "PRE", "BL", "BLB", True)
    wire(terminal("PRE", (102, 23), "PRE"), (102, 35))
    wire(eq["G"], (134, 35))
    dots.extend([(102, 35), (134, 35)])
    circle(g, 102, 23)
    _pre(g, 88, 23)
    label(g, 134, 69, sub("M", "EQ"))

    # Keep each cross-coupling line continuous where it passes the
    # unconnected gate spine. Dot only the two ends of the cross wire.
    gates, word = [], []
    for i, (bl, ax, s, bus, q, qb, net) in enumerate(
        [(21, 56, 94, 119, "Q", "QB", "BL"), (247, 212, 174, 149, "QB", "Q", "BLB")]
    ):
        side = 1 - 2 * i
        suffix = str(i + 1)
        pc = device("Precharge " + suffix, bl, 35, True, side, "PRE", "supply", net)
        gates.append(pc["G"])
        wire(pc["S"], (bl, 14))
        wire(pc["D"], (bl, 202), terminal("Column " + net, (bl + side * 26, 202), net))
        wire((bl, 61), eq["D" if i else "S"])
        dots.extend([(bl, 61), (bl, 139)])
        label(g, bl + side * 27, 25, sub("M", "PC" + suffix))
        label(g, bl + side * 13, 53, net, RED if i else BLUE)

        pu = device("Pull-up " + suffix, s, 113, True, side, qb, "cell_supply", q)
        pd = device("Pull-down " + suffix, s, 167, False, side, qb, "return" + suffix, q)
        access = device("Access " + suffix, ax, 139, False, -1, "WL", q, net, True, bool(i))
        wire(pu["S"], (s, 94))
        wire(pd["S"], terminal("GND" + suffix, (s, 184), "return" + suffix))
        ground(g, s, 184)
        wire(pu["D"], pd["D"])
        wire(pu["G"], (bus, 113), (bus, 167), pd["G"])
        wire(access["D"], (bl, 139))
        wire(access["S"], (s, 139))
        wire(access["G"], (ax, 79))
        word.append((ax, 79))
        height = 130 if not i else 148
        wire((s, height), (268 - bus, height))
        dots.extend([(s, 139), (s, height), (268 - bus, height)])
        label(g, s - 13 * side, 113, sub("M", "PU" + suffix))
        label(g, s - 13 * side, 167, sub("M", "PD" + suffix))
        label(g, ax - 14 * side, 113, sub("M", "AX" + suffix))
        label(g, s - 11 * side, 130, q, RED if i else BLUE)
    wire(*gates)
    wire(terminal("WL", (13, 79), "WL"), word[-1], terminal("WL far", (255, 79), "WL"))
    dots.extend(word)
    for x in (13, 255):
        circle(g, x, 79)
    label(g, 13, 70, "WL")
    for p in dots:
        dot(g, *p)
    spec = dict(pins=pins, expected=expected, wires=wires, dots=dots, rails=rails)
    errors = audit(spec)
    if errors:
        raise ValueError(errors)

    io = group(root, "Differential read and write interface")
    block(io, 47, 193, 174, 19)
    label(io, 134, 202, "Differential sense amplifier and write driver")
    for x, text in [
        (60, "SE"),
        (109, sub("D", "OUT") + [(" = 0", False)]),
        (159, sub("D", "IN") + [(" = 1", False)]),
        (208, "WE"),
    ]:
        line(io, (x, 212), (x, 223))
        circle(io, x, 223)
        label(io, x, 231, text)

    g = group(root, "Read discharge and write sink")
    signal_path(g, [(29, 91), (29, 147), (67, 147), (67, 179)], BLUE)
    signal_path(g, [(190, 147), (239, 147), (239, 190)], RED)
    label(g, 47, 160, sub("I", "RD"), BLUE)
    label(g, 215, 160, sub("I", "WR"), RED)
    label(g, 134, 247, "(a)  6T bit cell and column interface", size=8.4)
    return spec


def _butterfly(root):
    """Draw VTC and its transpose at the same physical scale on both axes."""
    g = group(root, "DC stability / matched inverters")
    n = 190

    def xy(x, y):
        return (302 + x * n, 210 - y * n)

    ticks = [j / 5 for j in range(6)]
    draw_grid(g, (302, 20, 492, 210), [xy(v, 0)[0] for v in ticks], [xy(0, v)[1] for v in ticks])
    reserve(g, 447, 32, 79, 14, legend=True)
    reserve(g, 447, 56, 60, 32)
    reserve(g, 345, 169, 75, 14, legend=True)
    reserve(g, 345, 187.5, 46, 21)
    for i in range(6):
        v = i / 5
        if 0 < i < 5:
            line(g, xy(0, v), xy(-0.014, v), INK, 0.66, "Tick")
            line(g, xy(v, 0), xy(v, -0.014), INK, 0.66, "Tick")
        label(g, xy(v, 0)[0], 219, f"{v:g}", size=7)
        label(g, 291, xy(0, v)[1], f"{v:g}", size=7)
    label(g, 397, 231, sub("V", "Q") + [(" (V)", False)])
    label(g, 275, 115, sub("V", "QB") + [(" (V)", False)]).rotation = 270
    dashed(g, xy(0.30, 0.30), xy(0.70, 0.70), "BCBCBC", 0.5)
    path(g, [xy(0, 0), xy(0, 1), xy(1, 1), xy(1, 0), xy(0, 0)], INK, 0.78, "Axes")
    for read, c in [(False, HOLD), (True, BLUE)]:
        x, y, size = margin_square(read)
        if not read:
            x, y = y, x
        a, b = xy(x, y + size)
        d = size * n
        fill = "E8E8FF" if read else "EFEFEF"
        block(g, a, b, d, d, c=c, fill=fill)
        dim_y = b + (0.5 if read else 0.83) * d
        annotate(g, (a, dim_y), (a + d, dim_y), "dimension", c)
        # Keep each key in the open corner next to its operating condition.
        key, row = (411, 32) if read else (311, 169)
        legend = line(g, (key, row), (key + 12, row), c, 1.17, "VTC swatch")
        if not read:
            legend.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        label(g, key + 43, row, ("Read" if read else "Hold") + f"   {size * 1000:.0f} mV", c)
    for read, c in [(False, HOLD), (True, BLUE)]:
        vtc_pts = [(i / 600, vtc(i / 600, read)) for i in range(601)]
        for mirror in [False, True]:
            pts = [xy(y, x) if mirror else xy(x, y) for x, y in vtc_pts]
            obj = path(
                g, pts, c, 1.26 if read else 1.12, ("Read" if read else "Hold") + " inverter"
            )
            if not read:
                obj.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    label(g, 447, 45, sub("V", "DD") + [(" = 1 V", False)])
    label(g, 447, 56, "BL = BLB = 1 V", BLUE)
    label(g, 447, 67, "WL high", BLUE)
    label(g, 345, 182, "WL low", HOLD)
    label(g, 345, 193, "Access off", HOLD)
    label(g, 387, 247, "(b)  Hold and read noise margins", size=8.4)


def _timing(root):
    """One common time base for switch activity and actual node trajectories."""

    def x(t):
        return 46 + t * 0.73

    g = group(root, "Control intervals")
    for a, b, heading, ink, fill in [
        (0, 120, "Precharge", INK, "F6F6F6"),
        (120, 250, "Read 0", BLUE, "F2F2FF"),
        (250, 360, "Restore", INK, "F6F6F6"),
        (360, 550, "Write 1", RED, "FEF2F2"),
        (550, 600, "Hold", INK, "F6F6F6"),
    ]:
        path(
            g, [(x(a), 256), (x(b), 256), (x(b), 383), (x(a), 383)], fill, 0.01, "Phase band", True
        )
        label(g, x((a + b) / 2), 263, heading, ink)
    for edge in [0, 120, 250, 360, 550, 600]:
        dashed(g, (x(edge), 256), (x(edge), 383), "ADADAD", 0.5)
    for y, on, high, tag, c in [
        (281, PRE, True, "PRE", INK),
        (296, WL, False, "WL", INK),
        (311, SE, False, "SE", BLUE),
        (326, WE, False, "WE", RED),
    ]:
        if tag == "PRE":
            _pre(g, 23, y - 4)
        else:
            label(g, 23, y - 4, tag, c)
        quiet = y - 8 * high
        level = y - 8 * (not high)
        pts = [(x(0), quiet)]
        for a, b in on:
            if a == 0:
                pts = [(x(0), level)]
            else:
                pts.extend([(x(a), quiet), (x(a), level)])
            pts.extend([(x(b), level), (x(b), quiet)])
        path(g, pts + [(x(600), quiet)], c, 0.99, tag)
    data = trajectory()
    g = group(root, "Storage node and bit line response")
    for y, k in [(352, 3), (379, 1)]:
        label(g, 494, y - 18, "1 V", size=7)
        label(g, 494, y, "0 V", size=7)
        for j, c in [(0, BLUE), (1, RED)]:
            text = (("BL", "BLB") if k == 3 else ("Q", "QB"))[j]
            yy = y - 14 + 10 * j
            label(g, 14, yy, text, c)
            legend = line(g, (26, yy), (40, yy), c, 1.12, "Trace key")
            pts = [(x(row[0]), y - 18 * row[k + j]) for row in data]
            trace = path(g, pts, c, 1.15, text)
            if j:
                for item in [trace, legend]:
                    item.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    mark = SE[0][0]
    _, _, _, bl, blb = data[mark]
    v = 352 - 18 * bl
    dashed(g, (x(mark), 311), (x(mark), v), BLUE, 0.52)
    circle(g, x(mark), v, 1.4, WHITE, BLUE, "Sense instant")
    label(g, x(185), 348, f"BLB − BL = {1000 * (blb - bl):.0f} mV", BLUE)
    t, q, *_ = max(data[120:250], key=lambda row: row[1])
    circle(g, x(t), 379 - 18 * q, 1.3, WHITE, BLUE, "Read disturb")
    label(g, x(204), 369, f"{1000 * q:.0f} mV", BLUE)
    annotate(g, (x(183), 370), (x(t) + 1.4, 379 - 18 * q - 1.1), "leader", BLUE)
    for a, b in zip(data, data[1:]):
        if a[1] <= a[2] and b[1] > b[2]:
            fraction = (a[2] - a[1]) / (b[1] - b[2] + a[2] - a[1])
            t = a[0] + fraction
            v = a[1] + fraction * (b[1] - a[1])
            circle(g, x(t), 379 - 18 * v, 1.5, WHITE, INK, "Q = QB")
            annotate(g, (x(462), 370), (x(t) + 2.5, 379 - 18 * v), "leader", INK)
            label(g, x(495), 370, f"Flip at {t:.0f} ps")
    for t in range(0, 601, 100):
        line(g, (x(t), 383), (x(t), 386), INK, 0.66, "Tick")
        label(g, x(t), 392, str(t), size=7)
    line(g, (x(0), 383), (x(600), 383), INK, 0.75, "Time axis")
    label(g, 265, 403, "Time (ps)")
    label(g, 252, 416, "(c)  Read and write waveforms", size=8.4)


def sram():
    deck, root = canvas(425)
    _cell(group(root, "(a) 6T bit cell and column interface"))
    _butterfly(group(root, "(b) Hold and read noise margins"))
    _timing(group(root, "(c) Read and write waveforms"))
    return deck
