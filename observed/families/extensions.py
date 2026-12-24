"""Extend surviving supports in a single planar section of a prism or turn."""

from math import atan2, hypot, pi, sqrt, tau
from decimal import Decimal

from worker import Gap, place, source, validate
from solids import local
from translate import loop, num, vec

EPS = 1e-8  # Witness location in a transformed frame, never a judge tolerance.


def contains(edge, q):
    x, y = q
    if "line" in edge:
        (a, b), (c, d) = edge["line"]
        dx, dy = c-a, d-b
        length = hypot(dx, dy)
        return (abs(dx*(y-b) - dy*(x-a)) < EPS*length
                and EPS*length < (x-a)*dx + (y-b)*dy < (length-EPS)*length)
    if "arc" not in edge:
        raise Gap("no evidenced conic section")
    arc = edge["arc"]
    a, b = arc["center"]
    if abs(hypot(x-a, y-b) - arc["radius"]) >= EPS:
        return False
    sweep = arc["sweep"]
    delta = atan2(y-b, x-a) - arc["start"]
    return abs(sweep) == tau or EPS < (delta if sweep > 0 else -delta) % tau < abs(sweep)-EPS


def selected(p, points):
    hits = set()
    for point in points:
        x, y, z = local(p, point)
        if p["kind"] == "extrude":
            if not EPS < z < p["height"]-EPS:
                raise Gap("need side witnesses")
            q = x, y
        elif p["kind"] == "revolve" and p["angle"] == tau:
            q = hypot(x, y), z
        else:
            raise Gap("need prism or full turn")
        match = [(i, j) for i, path in enumerate(p["profile"])
                 for j, edge in enumerate(path) if contains(edge, q)]
        if len(match) != 1 or match[0] in hits:
            raise Gap("ambiguous or repeated witness")
        hits.add(match[0])
    return hits


def extend(p, points):
    hits = selected(p, points)
    paths = p["profile"]
    if not hits:
        raise Gap("no selected faces")
    if len(paths) > 1:
        if any(i == 0 or len(paths[i]) != 1 or
               abs(paths[i][0].get("arc", {}).get("sweep", 0)) != tau for i, j in hits):
            raise Gap("need separate through holes")
        return dict(p, profile=[path for i, path in enumerate(paths) if (i, 0) not in hits])
    path = paths[0]
    removed = {j for i, j in hits}
    if len(path) == 4 and removed == {0, 2} and p["kind"] == "extrude":
        a, b = (path[i].get("arc") for i in (1, 3))
        if (a and b and a["center"] == b["center"] == [0, 0]
                and a["radius"] == b["radius"] and all("line" in path[i] for i in removed)):
            return dict(kind="cylinder", frame=p["frame"], radius=a["radius"], height=p["height"])
    if len(removed) not in (1, 3) or max(removed) - min(removed) + 1 != len(removed):
        raise Gap("need one corner or three sides of a recess")
    i, j = min(removed), max(removed)
    if i == 0 or j+1 >= len(path):
        raise Gap("selection crosses loop seam")
    before, after = path[i-1], path[j+1]
    if "line" not in before:
        raise Gap("need straight first support")
    a, b = before["line"]
    if "arc" in after and p["kind"] == "revolve":
        arc = after["arc"]
        x, y = arc["center"]
        r = arc["radius"]
        if x != 0 or arc["sweep"] <= 0 or "arc" not in path[i]:
            raise Gap("need an upper spherical arc")
        if a[0] == b[0] and 0 < a[0] < r:
            q = [a[0], y + sqrt(r*r-a[0]*a[0])]
        elif a[1] == b[1] == y:
            q = [r, y]
        else:
            raise Gap("ambiguous sphere intersection")
        start = atan2(q[1]-y, q[0])
        end = arc["start"] + arc["sweep"]
        if not 0 <= start < arc["start"] < end <= pi/2 + EPS:
            raise Gap("wrong spherical branch")
        replacement = [{"line": [a, q]}, {"arc": dict(arc, start=start, sweep=end-start)}]
    elif "line" in after:
        c, d = after["line"]
        u, v = b[0]-a[0], b[1]-a[1]
        s, t = d[0]-c[0], d[1]-c[1]
        det = u*t - v*s
        if det == 0:
            if (len(removed) != 3 or (c[0]-a[0])*v != (c[1]-a[1])*u
                    or u*s + v*t <= 0 or (c[0]-b[0])*u + (c[1]-b[1])*v <= 0):
                raise Gap("need aligned recess lips")
            replacement = [{"line": [a, d]}]
        else:
            k = ((c[0]-a[0])*t - (c[1]-a[1])*s)/det
            q = [a[0]+k*u, a[1]+k*v]
            for axis in range(2):
                if c[axis] == d[axis]:
                    q[axis] = c[axis]
            if len(removed) != 1 or k <= 0 or (d[0]-q[0])*s + (d[1]-q[1])*t <= 0:
                raise Gap("support reverses")
            replacement = [{"line": [a, q]}, {"line": [q, d]}]
    else:
        raise Gap("unsupported second support")
    return dict(p, profile=[path[:i-1] + replacement + path[j+2:]])


def bands(path):
    """Tile a simple orthogonal outline by horizontal strips."""
    edges = [e["line"] for e in path]
    levels = sorted({a[1] for a, b in edges})
    for low, high in zip(levels, levels[1:]):
        mid = (low+high)/2
        xs = sorted(a[0] for a, b in edges if min(a[1], b[1]) < mid < max(a[1], b[1]))
        if not xs or len(xs) % 2:
            raise Gap("unpaired boundary")
        for left, right in zip(xs[::2], xs[1::2]):
            x, y, w, h = map(lambda n: Decimal(str(n)), (left, low, right, high))
            yield f"rect({num(w-x)},{num(h-y)},center:{vec([(x+w)/2,(y+h)/2])})"


def compact(p):
    if p.get("kind") not in ("extrude", "revolve") or p.get("angle", tau) != tau:
        return source(p)
    path, *holes = p["profile"]
    turn = p["kind"] == "revolve"
    f = p["frame"]
    plane = place(f["origin"], [-v for v in f["y"]] if turn else f["z"], f["x"])
    lines = ["partdown 2", 'part "Benchmark" {', f"  sketch plan0 on {plane} {{"]
    if any("arc" in e for e in path):
        # Let the implicit closing chord replace one straight side.
        i = next((i for i, e in enumerate(path) if "line" in e), None)
        if i is None:
            return source(p)
        region = path[i+1:] + path[:i]
        terms = [loop(region, 0, 0)]
    elif all("line" in e and any(x == y for x, y in zip(*e["line"])) for e in path):
        terms = list(bands(path))
    else:
        return source(p)
    n = 0
    for k, term in enumerate(terms + [loop(h, 0, 0) for h in holes]):
        lines.append(f"    r0_{n} = {term}")
        if n:
            op = "+" if k < len(terms) else "-"
            lines.append(f"    r0_{n+1} = r0_{n-1} {op} r0_{n}")
            n += 1
        n += 1
    call = "revolve(plan0,axis:y,at:0)" if turn else f"extrude(plan0,{num(p['height'])})"
    text = "\n".join(lines + ["  }", f"  body0 = {call}", "}", ""])
    validate(text)
    return text
