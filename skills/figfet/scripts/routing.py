"""Orthogonal print-point routing. Keep device bodies and foreign nets out of a wire."""

from heapq import heappop, heappush
import math


def _pair(pair):
    x, y = pair
    if not all(isinstance(n, (int, float)) and math.isfinite(n) for n in (x, y)):
        raise ValueError("expected finite coordinates")
    return x, y


def _rect(rect, margin=0):
    left, t, r, b = rect
    _pair((left, t))
    _pair((r, b))
    if r < left or b < t:
        raise ValueError("reversed rectangle")
    return left - margin, t - margin, r + margin, b + margin


def _intersects(a, b, box):
    x, y = a
    u, v = b
    left, t, r, d = box
    return max(x, u) >= left and min(x, u) <= r and max(y, v) >= t and min(y, v) <= d


def _simplify(points):
    result = []
    for p in points:
        if result and p == result[-1]:
            continue
        if len(result) > 1:
            a, b = result[-2:]
            if a[0] == b[0] == p[0] or a[1] == b[1] == p[1]:
                if not all(min(x, z) <= y <= max(x, z) for x, y, z in zip(a, b, p)):
                    raise ValueError("route doubles back")
                result.pop()
        result.append(p)
    return result


def mirror_path(points, axis):
    """Reflection about the vertical axis. Preserve endpoint order."""
    _pair((axis, 0))
    return [(2 * axis - x, y) for x, y in map(_pair, points)]


def place_pair(axis, y, spans, *, size, boxes=(), clearance=2, bounds=None):
    """Choose a symmetric center pitch. Both full device boxes must fit."""
    _pair((axis, y))
    width, height = _pair(size)
    if min(width, height) <= 0 or not math.isfinite(clearance) or clearance < 0:
        raise ValueError("invalid pair dimensions")
    forbidden = [_rect(b, clearance) for b in boxes]
    limits = _rect(bounds) if bounds is not None else None
    for span in spans:
        _pair((span, 0))
        if span < width + clearance:
            continue
        centers = [(axis - span / 2, y), (axis + span / 2, y)]
        footprints = [
            (x - width / 2, y - height / 2, x + width / 2, y + height / 2) for x, _ in centers
        ]
        if limits and any(
            not _intersects(pt, pt, limits) for f in footprints for pt in (f[:2], f[2:])
        ):
            continue
        if not any(_intersects(f[:2], f[2:], b) for f in footprints for b in forbidden):
            return centers
    raise ValueError("no clear mirrored device pair")


def route_path(start, end, boxes=(), *, clearance=2, occupied=(), via=(), bounds=None):
    """Minimize bends then length on obstacle-edge tracks, honoring ordered waypoints.

    Obstacles and foreign segments are closed. Clearance is the minimum
    centerline distance in the caller's units. With zero clearance keep one
    grid unit to prevent an accidental short. Supply an explicit routing window
    to prevent detours outside a panel. Crossing another net requires choosing
    a corridor separately, never a bridge or an implicit junction.
    """
    if not math.isfinite(clearance) or clearance < 0:
        raise ValueError("invalid clearance")
    gap = clearance or 1
    start, end = _pair(start), _pair(end)
    targets = tuple(map(_pair, via)) + (end,)
    if len(set((start,) + targets)) != len(targets) + 1:
        raise ValueError("repeated waypoint")
    obstacles = [_rect(b) for b in boxes]
    for a, b in occupied:
        x, y = _pair(a)
        u, v = _pair(b)
        if x != u and y != v:
            raise ValueError("foreign wire must be orthogonal")
        obstacles.append((min(x, u), min(y, v), max(x, u), max(y, v)))
    limits = _rect(bounds) if bounds is not None else None

    def inside(p):
        return limits is None or _intersects(p, p, limits)

    def free(a, b):
        for left, t, r, d in obstacles:
            if (
                max(a[0], b[0]) > left - gap
                and min(a[0], b[0]) < r + gap
                and max(a[1], b[1]) > t - gap
                and min(a[1], b[1]) < d + gap
            ):
                return False
        return True

    pins = (start,) + targets
    if any(not inside(p) or not free(p, p) for p in pins):
        raise ValueError("endpoint or waypoint outside window or inside keepout")
    if len(targets) == 1:
        if (start[0] == end[0] or start[1] == end[1]) and free(start, end):
            return [start, end]
        for corner in [(end[0], start[1]), (start[0], end[1])]:
            if free(start, corner) and free(corner, end):
                return [start, corner, end]
    # A sparse visibility graph. Never sample a long wire in fixed pixel steps.
    xs, ys = map(set, zip(*pins))
    if limits is not None:
        xs.update(limits[::2])
        ys.update(limits[1::2])
    elif len(targets) > 1:
        xs.update((min(xs) - gap, max(xs) + gap))
        ys.update((min(ys) - gap, max(ys) + gap))
    for left, t, r, d in obstacles:
        xs.update((left - gap, r + gap))
        ys.update((t - gap, d + gap))
    if len(xs) * len(ys) > 100000:
        raise ValueError("limit obstacles to the local panel")
    neighbors = {}
    for track, along, axis in [(ys, xs, 0), (xs, ys, 1)]:
        for m in sorted(track):
            prev = None
            for n in sorted(along):
                p = (n, m) if axis == 0 else (m, n)
                if not inside(p) or not free(p, p):
                    continue
                if prev is not None and free(prev, p):
                    neighbors.setdefault(prev, []).append((p, axis))
                    neighbors.setdefault(p, []).append((prev, axis))
                prev = p
    queue = [(0, 0, (start,), -1, 0)]
    best = {}
    visited = 0
    while queue:
        visited += 1
        if visited > 100000:
            raise ValueError("split this route into smaller corridors")
        bends, length, trail, axis, i = heappop(queue)
        p = trail[-1]
        state = p, axis, i
        # A waypoint can be reached from opposite directions. Only prune an
        # earlier visit if it leaves every still-available track accessible.
        if len(targets) > 1:
            used = frozenset(trail)
            known = best.setdefault(state, [])
            if any(prev <= used for prev in known):
                continue
            known.append(used)
        elif state in best:
            continue
        else:
            best[state] = (bends, length)
        if i == len(targets):
            result = _simplify(trail)
            for j, (a, b) in enumerate(zip(result, result[1:])):
                if any(
                    _intersects(
                        a, b, (min(c[0], d[0]), min(c[1], d[1]), max(c[0], d[0]), max(c[1], d[1]))
                    )
                    for c, d in zip(result[j + 2 :], result[j + 3 :])
                ):
                    raise ValueError("waypoints form a self-intersection")
            return result
        for q, d in neighbors.get(p, ()):
            if q in trail or q in targets[i + 1 :]:
                continue
            heappush(
                queue,
                (
                    bends + int(axis != -1 and d != axis),
                    length + abs(q[d] - p[d]),
                    trail + (q,),
                    d,
                    i + int(q == targets[i]),
                ),
            )
    raise ValueError("no unobstructed route on the available tracks")


def place_label(size, candidates, *, boxes=(), wires=(), clearance=1.5, bounds=None):
    """Try ordered center anchors, keeping a full text rectangle clear."""
    w, h = _pair(size)
    if w <= 0 or h <= 0 or not math.isfinite(clearance) or clearance < 0:
        raise ValueError("invalid label size or clearance")
    obstacles = [_rect(b) for b in boxes]
    segments = list(wires)
    for p in candidates:
        x, y = _pair(p)
        a, b = (x - w / 2, y - h / 2), (x + w / 2, y + h / 2)
        expanded = _rect((*a, *b), clearance)
        if bounds is not None and not all(_intersects(q, q, _rect(bounds)) for q in (a, b)):
            continue
        if any(_intersects(r[:2], r[2:], expanded) for r in obstacles):
            continue
        if any(_intersects(u, v, expanded) for u, v in segments):
            continue
        return x, y
    raise ValueError("no clear label anchor, reserve more space")
