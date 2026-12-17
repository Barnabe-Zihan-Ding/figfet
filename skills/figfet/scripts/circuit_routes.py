"""Local routing checks on the native page, without assuming an electrical netlist."""

from collections import defaultdict
import math

WIRES = {"Signal", "Conductor", "Supply rail", "Wire"}


def _point(xy):
    # Quantize sub-EMU grouping noise only. Work in placed points.
    return tuple(round(value, 3) for value in xy)


def _between(p, a, b):
    return all(min(x, y) <= v <= max(x, y) for v, x, y in zip(p, a, b))


def _free_lane(start, finish, marks):
    # A near-aligned pair can still have a device or a label between its ends.
    # Ignore conductors here. A reviewer must decide where to cross or connect.
    axis = int(abs(start[1] - finish[1]) > abs(start[0] - finish[0]))
    left, right = sorted((start[axis], finish[axis]))
    top, bottom = sorted((start[1 - axis], finish[1 - axis]))
    for mark in marks:
        if not mark.text and mark.name in WIRES | {"Junction"}:
            continue
        x, y, u, v = mark.box
        if axis:
            x, y, u, v = y, x, v, u
        if x >= right - 1 or u <= left + 1:
            continue
        if y <= bottom + 0.5 and v >= top - 0.5:
            return False
    return True


def inspect_routes(marks):
    """Return clear dot errors and optional reviews of long returning gate routes."""
    edges = []
    neighbors = defaultdict(list)
    pins = set()
    dots = {}
    gates = {}
    for m in marks:
        if m.text:
            continue
        a, b = _point(m.a), _point(m.b)
        if (
            m.name in WIRES
            and m.kind == "line"
            and m.solid
            and a != b
            and (a[0] == b[0] or a[1] == b[1])
        ):
            edges.append((a, b))
            neighbors[a].append(b)
            neighbors[b].append(a)
        elif m.name == "Junction":
            dots[_point(m.center)] = m.id
        else:
            pins.update((a, b, _point(m.center)))
            if m.name == "Gate lead":
                gates[b] = m.id
    errors, review = [], []
    for p, ident in dots.items():
        if p in pins:
            continue
        # A through-wire supplies two directions even when drawn as one line.
        arms = {
            (axis, end[axis] > p[axis])
            for a, b in edges
            if _between(p, a, b)
            for end in (a, b)
            for axis in (0, 1)
            if end[axis] != p[axis]
        }
        if len(arms) == 2 and len({axis for axis, _ in arms}) == 2:
            errors.append(
                f"Junction #{ident}: plain elbow at {p} has only two arms. Remove its dot"
            )

    for gate, ident in gates.items():
        if len(neighbors[gate]) != 1:
            continue
        chain = [gate, neighbors[gate][0]]
        while len(chain) < 5:
            prev, here = chain[-2:]
            nxt = neighbors[here]
            if len(nxt) != 2 or here in dots or here in pins:
                break
            other = nxt[1] if nxt[0] == prev else nxt[0]
            if other in chain or any(
                p not in (here, other) and _between(p, here, other) for p in dots
            ):
                break
            chain.append(other)
        if len(chain) != 5:
            continue
        _, start, far, back, end = chain
        axis = int(start[1] == far[1])
        # Two long lateral legs returning to within a gate gap of the same row.
        if (
            gate[1 - axis] != start[1 - axis]
            or far[1 - axis] != back[1 - axis]
            or back[axis] != end[axis]
            or abs(start[1 - axis] - end[1 - axis]) > 3.5
            or math.dist(far, back) < 15
            or min(math.dist(start, far), math.dist(back, end)) < 20.4
        ):
            continue
        if _free_lane(start, end, marks):
            review.append(
                f"Gate lead #{ident}: review long return between {start} and {end}. "
                "Try aligning the two terminals. Recheck every crossing against the pin table"
            )
    return errors, review
