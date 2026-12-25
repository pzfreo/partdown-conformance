"""Translate only live modelling requests into the audited Partdown subset."""

import math
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "evidence/tools")]
from edges import expand_prism, round_elbow  # noqa: E402
from edges import tangent_rim, joined_box, parallel_box, successive, inset  # noqa: E402
from profiles import (  # noqa: E402
    rounded_shell,
    expand_cylinder,
    move_sides,
    finish_turn,
    finish_holes,
)
from rounds import rims, bevel  # noqa: E402
from solids import shifted, box_walls, draft_planes, edit, hollow  # noqa: E402
import rewrite as rules  # noqa: E402
from split import validate, contact_guard  # noqa: E402
from live_build import NamedOperandRequired, steps, build  # noqa: E402
from translate import Gap, model, place, profile, num  # noqa: E402


def stock_radius(stock, origin):
    """Conservative distance to every point, using only input dimensions."""
    if stock.get("kind") not in {"box", "cone", "cylinder", "sphere", "torus"}:
        raise Gap("need a primitive stock bound")
    reach = sum(stock.get("size", [])) + sum(
        stock.get(k, 0) for k in ("height", "bottom", "top", "radius", "minor", "major")
    )
    return 2 * (1 + math.dist(stock["frame"]["origin"], origin) + reach)


def append_cut(text, support, region, depth, start=None):
    # R030a, R031a, R069 and R070. Cut inward from an explicit frame.
    n = text.count("  sketch ")
    lines = rules.sketch(n, "xy", 0, region)
    lines[0] = lines[0].replace("xy(0)", support)
    offset = "" if start is None else f"from:{num(start)},"
    lines.append(f"  body{n} = cut(plan{n},{offset}depth:{num(depth)})")
    return "\n".join(text.splitlines()[:-1] + lines + ["}", ""])


def half(text, stock, o, direction):
    r = stock_radius(stock, o)

    def unit(v):
        h = math.hypot(*v)
        if not h:
            raise Gap("zero normal")
        return [x / h for x in v]

    z = unit(direction)
    index = min(range(3), key=lambda i: abs(z[i]))
    x = unit(rules.cross(z, [float(i == index) for i in range(3)]))
    return append_cut(text, place(o, z, x), rules.rect(2 * r, 2 * r, 0, 0), r)


def tangent_hole(tool):
    if len(tool["profile"]) != 2:
        return False
    outer, hole = tool["profile"]
    if (
        len(outer) != 4
        or any("line" not in s for s in outer)
        or len(hole) != 1
        or "arc" not in hole[0]
    ):
        return False
    c = hole[0]["arc"]
    if abs(c["sweep"]) != math.tau or c["radius"] <= 0:
        return False
    vertices = [s["line"][0] for s in outer]
    if len({tuple(v) for v in vertices}) != 4 or any(
        len(set(axis)) != 2 for axis in zip(*vertices)
    ):
        return False
    if any(
        side["line"][1] != end for side, end in zip(outer, vertices[1:] + vertices[:1])
    ):
        return False
    if any(
        a[0] != b[0] and a[1] != b[1]
        for a, b in zip(vertices, vertices[1:] + vertices[:1])
    ):
        return False
    clearances = [
        distance
        for values, z in zip(zip(*vertices), c["center"])
        for distance in (z - min(values), max(values) - z)
    ]
    return min(clearances) == c["radius"]


def intersect_profile(stock, tool):
    # First clip both ends, then cut out the complement of the footprint.
    # R034 and R053 preserve grouping, including holes.
    f = tool["frame"]
    support = place(f["origin"], f["z"], f["x"])
    radius = stock_radius(stock, f["origin"])
    h = tool["height"]
    outer = rules.rect(2 * radius, 2 * radius, 0, 0)
    shape = rules.profile(profile(tool), lambda a, b: (a, b))
    text = append_cut(source(stock), support, outer, radius)
    text = append_cut(text, support, outer, radius, -(h + radius))
    if tangent_hole(tool):
        # The complement of (A minus B) inside stock is the outside
        # of A together with B. Cut them separately at a point contact.
        boundary, op, hole = shape
        if op != "-":
            raise Gap("need a subtracted bore")
        text = append_cut(text, support, rules.combine(outer, "-", boundary), h, -h)
        return append_cut(text, support, hole, h, -h)
    return append_cut(text, support, rules.combine(outer, "-", shape), h, -h)


def exterior(stock, item):
    """Pieces covering the outside of item within the stock bound."""
    f = item["frame"]
    r = max(stock_radius(stock, f["origin"]), stock_radius(item, f["origin"]))
    k = item["kind"]
    if k == "box":
        outer = dict(shifted(item, [-r] * 3), size=[2 * r] * 3)
        yield from box_walls(outer, item)
        return

    def polygon(points):
        return [dict(line=[a, b]) for a, b in zip(points, points[1:] + points[:1])]

    # A full revolution of the enclosing meridian minus the item's section.
    outer = polygon([[0, -r], [r, -r], [r, r], [0, r]])
    if k in ("cylinder", "cone"):
        h = item["height"]
        bottom, top = (
            (item["radius"],) * 2 if k == "cylinder" else (item["bottom"], item["top"])
        )
        points = [[0, 0]]
        if bottom:
            points.append([bottom, 0])
        if top:
            points.append([top, h])
        inner = polygon(points + [[0, h]])
    elif k == "torus":
        inner = [
            dict(
                arc=dict(
                    center=[item["major"], 0],
                    radius=item["minor"],
                    start=0,
                    sweep=math.tau,
                )
            )
        ]
    elif k == "sphere":
        inner = [
            dict(
                arc=dict(
                    center=[0, 0],
                    radius=item["radius"],
                    start=-math.pi / 2,
                    sweep=math.pi,
                )
            )
        ]
    else:
        raise Gap("unsupported exterior")
    yield dict(kind="revolve", frame=f, profile=[outer, inner])


def subtract_history(stock, tool):
    """Intersect stock with the complement of a Boolean history."""
    if "op" in stock or "frame" not in stock:
        raise Gap("need a primitive stock bound")
    f = stock["frame"]
    r = stock_radius(stock, f["origin"])
    # Only the complement inside stock matters. Start with a cube containing
    # stock and reverse each operation in order, including the initial join.
    origin = [x - r for x in f["origin"]]
    axes = dict(x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1])
    history = dict(kind="box", frame=dict(origin=origin, **axes), size=[2 * r] * 3)
    inverse = {"join": "difference", "cut": "union"}
    for action, item in steps(tool):
        if action == "intersection" and "op" not in item:
            for piece in exterior(stock, item):
                history = dict(op="union", a=history, b=piece)
            continue
        if action not in inverse or "op" in item:
            raise Gap("cannot complement this history")
        history = dict(op=inverse[action], a=history, b=item)
    return translate_history(dict(op="intersection", a=history, b=stock))


def lower(request):
    if request.get("op") in ("fillet", "chamfer"):
        stock = request["a"]
        if stock.get("op") == "fillet" or stock.get("kind") == "extrude":
            try:
                return translate_history(tangent_rim(stock, request["feature"]))
            except (Gap, rules.Gap):
                pass
        if stock.get("op") == "union":
            try:
                p = joined_box(stock["a"], stock["b"])
            except Gap:
                return translate_history(
                    round_elbow(stock["a"], stock["b"], request["feature"])
                )
            return translate_history(
                dict(request, a=parallel_box(p, request["feature"]))
            )
        if stock.get("op") in ("fillet", "chamfer"):
            p = stock["a"]
            if p.get("kind") == "extrude":
                if (
                    stock["op"] != request["op"]
                    or stock["feature"]["size"] != request["feature"]["size"]
                ):
                    return successive(p, stock["feature"], request["feature"])
            if p.get("kind") == "revolve":
                return source(finish_turn(p, stock["feature"], request["feature"]))
        if stock.get("op") == "difference" or (
            stock.get("kind") == "extrude" and len(stock["profile"]) > 1
        ):
            try:
                return source(finish_holes(stock, request["feature"]))
            except Gap:
                pass
        if stock.get("kind") == "revolve":
            return source(finish_turn(stock, request["feature"]))
        if stock.get("kind") in ("cylinder", "cone"):
            return rims(stock, [request["feature"]])
        if stock.get("op") in ("fillet", "chamfer") and stock["a"].get("kind") in (
            "cylinder",
            "cone",
        ):
            return rims(stock["a"], [stock["feature"], request["feature"]])
    if request.get("op") == "transform" and request["a"].get("op") == "transform":
        from translate import similarity

        base = request["a"]["a"]
        if "op" in base:
            raise Gap("transform of composite")
        moved, _ = similarity(base, request["a"]["matrix"])
        return source(dict(request, a=moved))
    if request.get("op") == "half":
        return half(
            source(request["a"]), request["a"], request["origin"], request["normal"]
        )
    if request.get("op") == "direct":
        if request["action"] == "chamfer_two":
            return bevel(request["a"], request["points"], request["values"])
        if request["action"] == "draft":
            stock = request["a"]
            text = source(stock)
            for o, d in draft_planes(stock, request["points"], request["values"]):
                text = half(text, stock, o, d)
            return text
        p = request["a"]
        if (
            p.get("kind") == "cylinder"
            and request["action"] == "offset"
            and request["values"][0] > 0
        ):
            return source(expand_cylinder(p, request["values"][0]))
        if p.get("kind") == "extrude" and request["action"] in (
            "offset_faces",
            "move_faces",
        ):
            try:
                return source(move_sides(request))
            except Gap:
                if request["action"] != "offset_faces":
                    raise
                return source(inset(p, request))
        if (
            p.get("op") == "direct"
            and p["action"] == request["action"] == "offset"
            and p["values"][0] > 0
            and request["values"][0] > 0
        ):
            return source(dict(p, values=[p["values"][0] + request["values"][0]]))
        try:
            changed = edit(request)
        except Gap:
            if request["action"] != "offset" or request["values"][0] <= 0:
                raise
            changed = expand_prism(p, request["values"][0])
        return source(changed)
    if request.get("op") == "shell":
        stock = request["a"]
        if stock.get("op") == "fillet" and stock["a"].get("kind") == "box":
            return source(rounded_shell(stock, request["feature"]))
        if stock.get("kind") in {"cone", "cylinder", "box", "sphere"}:
            f = request["feature"]
            cavity = hollow(stock, f["points"], f["size"])
            return source(dict(op="difference", a=stock, b=cavity))
    if request.get("op") in ("intersection", "difference", "union"):
        a, b = request["a"], request["b"]
        if b.get("op") == "difference":
            if request["op"] == "difference":
                try:
                    walls = list(box_walls(b["a"], b["b"]))
                except Gap:
                    return subtract_history(a, b)
                for wall in walls:
                    a = dict(op="difference", a=a, b=wall)
                return translate_history(a)
            if request["op"] == "intersection" and "op" not in b["a"]:
                # A intersect (B minus C) = (A intersect B) minus C.
                return translate_history(
                    dict(
                        op="difference",
                        a=dict(op="intersection", a=a, b=b["a"]),
                        b=b["b"],
                    )
                )
        if b.get("op") in ("union", "intersection", "difference") and "op" not in a:
            try:
                return translate_history(request)
            except NamedOperandRequired:
                if request["op"] == "difference":
                    return subtract_history(a, b)
                # A composite can be the running body in a commutative operation.
                return translate_history(dict(op=request["op"], a=b, b=a))
        if (
            request["op"] == "intersection"
            and b.get("kind") == "extrude"
            and a.get("kind")
            in {
                "box",
                "cylinder",
                "sphere",
                "torus",
                "cone",
            }
        ):
            return intersect_profile(a, b)
    return translate_history(request)


def source(request):
    if not __debug__:
        raise RuntimeError("evidence validation requires assertions")
    try:
        result = lower(request)
        validate(result)
    except AssertionError as exc:
        raise Gap("outside audited syntax") from exc
    return result


def translate_history(request):
    # Use sweep parameters as an intermediate form. Never compile this draft.
    if request.get("op") not in (
        None,
        "union",
        "difference",
        "intersection",
        "many",
        "fillet",
        "chamfer",
        "shell",
        "transform",
    ):
        raise Gap("no audited translation for operation")
    node = request
    while node.get("op") in (
        "union",
        "intersection",
        "difference",
        "many",
    ) and node.get("a"):
        node = node["a"]
        if node.get("op") in ("direct", "half"):
            raise Gap("Boolean following a reconstructed edit")
    history = steps(request)
    if any(action == "finish" for action, _ in history[:-1]):
        raise Gap("further edits after finish")
    if any("op" in tool for action, tool in history if action != "finish"):
        raise Gap("composite operand")
    draft = model(history)
    if "angle:" not in draft and history[-1][0] != "finish":
        try:
            # Separate sweeps retain both operands, including empty cuts.
            return rules.placed(draft)
        except rules.Gap:
            pass
    result = rules.rewrite(draft)
    contact_guard(draft)
    return result


class MeshProgram(str):
    """Standalone Partdown stock with one content-addressed STL sibling."""

    def __new__(cls, encoded):
        stem = "mesh-"+hashlib.sha256(encoded).hexdigest()+".stl"
        text = f'partdown 2\npart "Strip mesh" {{\n  stock = import("{stem}")\n}}\n'
        entry = super().__new__(cls,text)
        entry.filename = stem+".txt"
        entry.payload = encoded
        return entry

    def write_tool(self,folder):
        path = folder/self.filename
        binary = path.with_suffix("")
        if binary.exists() or binary.is_symlink() or path.is_symlink():
            raise ValueError("ambiguous STL sibling")
        if path.exists():
            if path.read_bytes()!=self.payload:
                raise ValueError("conflicting STL sibling")
        else:
            path.write_bytes(self.payload)


class Program(str):
    """A standard entry program and original case-local Partdown cutters."""

    def __new__(cls, text, tool, *extra):
        entry = super().__new__(cls, text)
        entry.tool = tool
        entry.filename = "tool-" + hashlib.sha256(tool.encode()).hexdigest() + ".part"
        assert text.count('part("' + entry.filename + '")') == 1
        entry.additional = {}
        for child in extra:
            name = "tool-" + hashlib.sha256(child.encode()).hexdigest() + ".part"
            assert name != entry.filename and name not in entry.additional
            assert text.count('part("' + name + '")') == 1
            entry.additional[name] = child
        return entry

    def write_tool(self, folder):
        for name, text in {self.filename:self.tool, **self.additional}.items():
            if isinstance(text, Program):
                text.write_tool(folder)
            path = folder / name
            if path.is_symlink() or (path.exists() and path.read_text() != text):
                raise ValueError("conflicting Partdown cutter")
            if not path.exists():
                path.write_text(text)


def run(request, cli, root, index, convert=None, record=None, render=None):
    if request.get("reset"):
        for path in root.glob("*.step"):
            path.unlink()
        return True
    try:
        if render is not None:
            text = render(request)
        elif convert is None:
            from combined import translate

            text = translate(request, source)
        else:
            text = source(convert(request))
    except (Gap, rules.Gap) as exc:
        if record:
            record(request, None, str(exc))
        return {"unsupported": str(exc)}
    if isinstance(text, (Program,MeshProgram)):
        text.write_tool(root)
    if record:
        record(request, text, None)
    archive = os.environ.get("PARTDOWN_OBSERVED_SOURCES")
    if archive:
        if isinstance(text, (Program,MeshProgram)):
            text.write_tool(Path(archive))
        data = text.encode()
        dest = Path(archive) / (hashlib.sha256(data).hexdigest() + ".part")
        if not dest.exists():
            dest.write_bytes(data)

    def diagnostic(message):
        if os.getenv("PARTDOWN_B18")=="dimensions":
            if (request.get("kind")=="through" and message=="loft sections must advance monotonically"
                    or request.get("action")=="draft" and message=="draft needs one linear pull below 90 degrees"):
                return {"invalid":message}
        if (os.getenv("PARTDOWN_B18")=="dimensions" and request.get("kind")=="sweep"
                and message=="invalid tube solid"):
            return {"invalid":message}
        if os.getenv("PARTDOWN_B18")=="dimensions" and request.get("op") in ("chamfer","fillet"):
            # The CLI exited 1 and emitted no STEP. The opt-in worker
            # checks the exact operation, point and diagnostic again.
            if message=="invalid edge finish edit" or message.startswith("kernel: edit: no edge at "):
                return {"invalid": message}
        if request.get("op") in ("intersection", "difference", "half"):
            last = text.splitlines()[-2].strip().split(" = ", 1)
            if (
                len(last) == 2
                and last[1].startswith("cut(")
                and message == f"kernel: {last[0]}: boolean removed all material"
            ):
                return {"empty": True}
        return None

    answer = build(request, cli, root, source=text, diagnostic=diagnostic, report_timeout=True)
    if "path" in answer:
        dest = root / f"{index}.step"
        Path(answer["path"]).rename(dest)
        answer["path"] = str(dest)
    return answer


if __name__ == "__main__":
    convert = None
    if os.environ.get("PARTDOWN_FAMILY_PILOT") == "largest":
        from families.junctions import convert
    if os.environ.get("PARTDOWN_FAMILY_PILOT") == "1":
        from families.models import reduce_request as convert
    with tempfile.TemporaryDirectory() as directory:
        for i, line in enumerate(sys.stdin):
            try:
                answer = run(json.loads(line), sys.argv[1], Path(directory), i, convert)
            except Exception as exc:
                answer = {"error": repr(exc)}
            print(json.dumps(answer), flush=True)
