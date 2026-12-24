"""Reconstruct face edits and circular edge finishes in local sections."""

import math

from solids import dot, local, shifted
from translate import Gap


def lines(vertices):
    return [dict(line=[a, b]) for a, b in zip(vertices, vertices[1:] + vertices[:1])]


def holes(p):
    for loop in p["profile"][1:]:
        if (
            len(loop) != 1
            or "arc" not in loop[0]
            or abs(abs(loop[0]["arc"]["sweep"]) - math.tau) > 1e-13
        ):
            raise Gap("need full circular holes")
        arc = loop[0]["arc"]
        yield arc["center"], arc["radius"]


def move_sides(request):
    """Move supporting lines in an orthogonal counterclockwise sketch."""
    p = request["a"]
    boundary = p["profile"][0]
    if not all("line" in s for s in boundary):
        raise Gap("need straight outside walls")
    edges = [s["line"] for s in boundary]
    if sum(a[0] * b[1] - a[1] * b[0] for a, b in edges) <= 0:
        raise Gap("need positive winding")
    axes = []
    for a, b in edges:
        equal = [i for i in range(2) if a[i] == b[i]]
        if len(equal) != 1 or (axes and equal[0] == axes[-1]):
            raise Gap("need rectangular turns")
        axes.append(equal[0])
    if axes[0] == axes[-1]:
        raise Gap("collinear sides")
    v = request["values"]
    moving = request["action"] == "move_faces"
    # Conjugating a translation by a rigid frame can leave roundoff in R R^T.
    if moving and math.dist(
        [x for i, x in enumerate(v) if i % 4 != 3], [1, 0, 0, 0, 1, 0, 0, 0, 1]
    ) > 32 * math.ulp(1.0):
        raise Gap("need pure translation")
    delta = [dot(p["frame"][axis], v[3::4]) for axis in "xy"] if moving else [0, 0]
    bores = list(holes(p))
    selected = set()
    for pt in request["points"]:
        x, y, z = local(p, pt)
        if not 0 < z < p["height"]:
            raise Gap("need side selection")
        q = [x, y]
        hits = []
        for i, ((a, b), k) in enumerate(zip(edges, axes)):
            if (
                abs(a[k] - q[k]) < 1e-8
                and (a[1 - k] - q[1 - k]) * (b[1 - k] - q[1 - k]) < 0
            ):
                hits.append(i)
        hits.extend(
            len(edges) + j
            for j, (c, r) in enumerate(bores)
            if abs(math.dist(c, q) - r) < 1e-8
        )
        if len(hits) != 1:
            raise Gap("ambiguous side")
        selected.add(hits[0])
    points = [list(a) for a, b in edges]
    for i, ((a, b), k) in enumerate(zip(edges, axes)):
        if i in selected:
            sign = math.copysign(1, b[1 - k] - a[1 - k]) * (1 - 2 * k)
            value = a[k] + (delta[k] if moving else sign * v[0])
            points[i][k] = points[(i + 1) % len(edges)][k] = value
    # When a step reaches its neighbouring wall the two pieces are collinear.
    for i, k in enumerate(axes):
        if (
            len(points) == 6
            and points[i] == points[(i + 1) % 6]
            and (edges[i - 1][1][k] - edges[i - 1][0][k])
            * (edges[(i + 1) % 6][1][k] - edges[(i + 1) % 6][0][k])
            > 0
        ):
            if bores:
                raise Gap("closed step with holes")
            return dict(
                p, profile=[lines([points[t % 6] for t in range(i + 2, i + 6)])]
            )
    # Only remove an inverted edge when it is the floor of a closed
    # rectangular recess between two collinear stretches of the same wall.
    for i, ((a, b), k) in enumerate(zip(edges, axes)):
        j = 1 - k
        if (points[(i + 1) % len(points)][j] - points[i][j]) * math.copysign(
            1, b[j] - a[j]
        ) <= 0:
            before, after = edges[i - 2], edges[(i + 2) % len(edges)]
            if (
                len(points) != 8
                or before[0][k] != after[0][k]
                or (before[1][j] - before[0][j]) * (b[j] - a[j]) <= 0
                or (a[k] - before[0][k]) * (b[j] - a[j]) * (1 - 2 * k) >= 0
                or not selected <= {(i - 1) % 8, (i + 1) % 8}
            ):
                raise Gap("crossed walls")
            points = [points[t % 8] for t in range(i + 3, i + 7)]
            break
    body = dict(p, profile=[lines(points)])
    for j, (center, r) in enumerate(bores):
        if len(edges) + j in selected:
            if moving:
                center = [a + b for a, b in zip(center, delta)]
            else:
                r -= v[0]
        if r > 0:
            tool = dict(
                kind="cylinder",
                frame=shifted(p, [*center, 0])["frame"],
                radius=r,
                height=p["height"],
            )
            body = dict(op="difference", a=body, b=tool)
    return body


def rounded(vertices, corners):
    """Replace selected right angles with tangent quarter circles or bevels."""
    starts = list(vertices)
    ends = list(vertices)
    arcs = {}
    for i, (act, r) in corners.items():
        q = vertices[i]
        a, b = vertices[i - 1], vertices[(i + 1) % len(vertices)]
        if (
            r <= 0
            or min(math.dist(a, q), math.dist(b, q)) <= r
            or (a[0] - q[0]) * (b[0] - q[0]) + (a[1] - q[1]) * (b[1] - q[1]) != 0
        ):
            raise Gap("need room for a right-angle finish")

        def toward(p):
            return [x + r * (y - x) / math.dist(q, p) for x, y in zip(q, p)]

        starts[i], ends[i] = toward(a), toward(b)
        if act == "fillet":
            c = [x + y - z for x, y, z in zip(starts[i], ends[i], q)]

            def angle(pt):
                return math.atan2(pt[1] - c[1], pt[0] - c[0])

            t = angle(starts[i])
            arcs[i] = dict(
                arc=dict(
                    center=c,
                    radius=r,
                    start=t,
                    sweep=math.remainder(angle(ends[i]) - t, math.tau),
                )
            )
        elif act != "chamfer":
            raise Gap("unknown finish")
    loop = []
    for i, q in enumerate(vertices):
        if (
            dot(
                [x - y for x, y in zip(q, vertices[i - 1])],
                [x - y for x, y in zip(starts[i], ends[i - 1])],
            )
            <= 0
        ):
            raise Gap("meeting finishes")
        loop.append(dict(line=[ends[i - 1], starts[i]]))
        if i in corners:
            loop.append(arcs.get(i, dict(line=[starts[i], ends[i]])))
    return loop


def finish_turn(p, *features):
    if (
        p.get("angle", math.tau) != math.tau
        or len(p["profile"]) != 1
        or not all("line" in s for s in p["profile"][0])
    ):
        raise Gap("need polygonal meridian")
    vertices = [s["line"][0] for s in p["profile"][0]]
    corners = {}
    for feature in features:
        if not feature["points"]:
            raise Gap("no circular edges")
        for pt in feature["points"]:
            x, y, z = local(p, pt)
            hits = [
                i
                for i, q in enumerate(vertices)
                if q[0] > 0 and math.dist(q, [math.hypot(x, y), z]) < 1e-8
            ]
            if len(hits) != 1 or hits[0] in corners:
                raise Gap("unresolved circular edge")
            corners[hits[0]] = (feature["act"], feature["size"])
    if not corners:
        raise Gap("no circular edges")
    return dict(p, profile=[rounded(vertices, corners)])


def finish_holes(stock, feature):
    """Rebuild through bores with a flared cutter on each selected end."""
    p = stock
    tools = []
    while p.get("op") == "difference" and p["b"].get("kind") == "cylinder":
        tools.append(p["b"])
        p = p["a"]
    if p.get("kind") == "box":
        h = p["size"][2]
        bores = []
    elif p.get("kind") == "extrude":
        h = p["height"]
        bores = list(holes(p))
        p = dict(p, profile=p["profile"][:1])
    else:
        raise Gap("need a drilled prism")
    for tool in reversed(tools):
        x, y, z = local(p, tool["frame"]["origin"])
        if tool["frame"]["z"] != p["frame"]["z"] or z > 0 or z + tool["height"] < h:
            raise Gap("need parallel through bores")
        bores.append(([x, y], tool["radius"]))
    d = feature["size"]
    if d <= 0 or d >= h or not feature["points"]:
        raise Gap("invalid bore finish")
    selected = set()
    for pt in feature["points"]:
        x, y, z = local(p, pt)
        hits = [
            (j, end)
            for j, (c, r) in enumerate(bores)
            for end in (0, 1)
            if math.hypot(math.dist(c, [x, y]) - r, z - end * h) < 1e-8
        ]
        if len(hits) != 1 or hits[0] in selected:
            raise Gap("need distinct circular hole rims")
        selected.add(hits[0])
    body = p
    for j, (c, r) in enumerate(bores):
        frame = shifted(p, [*c, 0])["frame"]
        vertices = [[0, 0]]
        arcs = {}
        for end in (0, 1):
            z = end * h
            if (j, end) not in selected:
                vertices.append([r, z])
                continue
            pair = [[r + d, z], [r, z + (1 - 2 * end) * d]]
            if feature["act"] == "fillet":
                arcs[len(vertices)] = dict(
                    arc=dict(
                        center=[r + d, pair[1][1]],
                        radius=d,
                        start=-math.pi if end else -math.pi / 2,
                        sweep=-math.pi / 2,
                    )
                )
            vertices.extend(pair[::-1] if end else pair)
        vertices.append([0, h])
        if (j, 0) in selected and (j, 1) in selected and 2 * d >= h:
            raise Gap("meeting hole finishes")
        loop = lines(vertices)
        for i, arc in arcs.items():
            loop[i] = arc
        cutter = dict(kind="revolve", frame=frame, profile=[loop])
        body = dict(op="difference", a=body, b=cutter)
    return body


def rounded_shell(stock, feature):
    """Offset a box with all four upright corners rounded, opening only caps."""
    from solids import box_faces, hollow

    p = stock["a"]
    w, d, h = p["size"]
    selected = set()
    for pt in stock["feature"]["points"]:
        x, y, z = local(p, pt)
        hits = [
            (a, b)
            for a in (0, w)
            for b in (0, d)
            if math.hypot(x - a, y - b) < 1e-8 and 0 < z < h
        ]
        if len(hits) != 1 or hits[0] in selected:
            raise Gap("need separate upright corners")
        selected.add(hits[0])
    if len(selected) != 4 or any(i != 2 for i, j in box_faces(p, feature["points"])):
        raise Gap("need four upright rounds and only cap openings")
    radius = stock["feature"]["size"]
    t = feature["size"]
    if not 0 < 2 * radius < min(w, d):
        raise Gap("meeting corner rounds")

    def prism(box, r):
        if r <= 0:
            return box
        a, b, height = box["size"]
        loop = rounded(
            [[0, 0], [a, 0], [a, b], [0, b]], {i: ("fillet", r) for i in range(4)}
        )
        return dict(kind="extrude", frame=box["frame"], height=height, profile=[loop])

    inner = hollow(p, feature["points"], t)
    return dict(op="difference", a=prism(p, radius), b=prism(inner, radius - t))


def expand_cylinder(p, t):
    """An outward parallel surface connects caps and barrel with quarter arcs."""
    r, h = p["radius"] + t, p["height"]
    vertices = [[0, -t], [r, -t], [r, h + t], [0, h + t]]
    loop = rounded(vertices, {1: ("fillet", t), 2: ("fillet", t)})
    return dict(kind="revolve", frame=p["frame"], profile=[loop])
