"""Translate operation requests only. This worker never receives the suite's answers."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from translate import (
    Gap,
    cap_feature,
    model,
    num,
    profile_blend,
    similarity,
    sweep,
    tools_for,
    vec,
)


class NamedOperandRequired(Gap):
    """The right operand needs a separate name in Partdown."""


def edge_history(shape):
    """Retain independent equal-size vertical corners or opposite circular rims.

    Each intermediate request is compiled. Rebuild its sketch or rim selector
    from the accumulated edge set, never from an expected shape or measurement.
    """
    f = shape["feature"]
    base = shape["a"]
    if f["act"] not in ("fillet", "chamfer") or base.get("op") != f["act"]:
        return base, f
    points = list(f["points"])
    while base.get("op") == f["act"]:
        previous = base["feature"]
        if previous["size"] != f["size"]:
            raise Gap("mixed blend sizes")
        points = previous["points"] + points
        base = base["a"]
    kind = base.get("kind")
    if kind not in ("box", "extrude", "cylinder"):
        raise Gap("edge selection on a composite")
    frame = base["frame"]
    h = base["size"][2] if kind == "box" else base["height"]
    identities = set()
    for point in points:
        delta = [a - b for a, b in zip(point, frame["origin"])]
        x, y, z = [sum(a * b for a, b in zip(delta, frame[k])) for k in "xyz"]
        if kind == "cylinder":
            if min(abs(z), abs(z - h)) >= 1e-8:
                raise Gap("non-cap selector")
            key = z > h / 2
        else:
            if not 1e-8 < z < h - 1e-8:
                raise Gap("mixed or adjacent edge edits")
            key = (round(x, 8), round(y, 8))
        if key in identities:
            raise Gap("edge already edited")
        identities.add(key)
    return base, dict(f, points=points)


def steps(shape):
    op = shape.get("op")
    if op is None:
        return [("join", shape)]
    a = shape["a"]
    if op == "transform":
        if "op" in a:
            raise Gap("transformation of a composite")
        return [("join", similarity(a, shape["matrix"])[0])]
    if op in ("fillet", "chamfer", "shell"):
        a, f = edge_history(shape)
        if "op" in a:
            raise Gap("edge selection on a composite")
        try:
            return [("join", a), ("finish", cap_feature(a, f))]
        except Gap:
            return profile_blend(a, f)
    if op == "many":
        tools = shape["tools"]
        base = steps(a) if a else []
        for p in tools:
            base.extend(tools_for("cut" if a else "join", p))
        return base
    act = {"union": "join", "difference": "cut", "intersection": "intersection"}[op]
    b = shape["b"]
    result = steps(a)
    for action, tool in tools_for(act, b):
        if tool.get("op") == "transform":
            tool = steps(tool)[0][1]
        if "op" in tool:
            raise NamedOperandRequired("composite right operand")
        result.append((action, tool))
    return result


def explicit_model(shape, point_edges):
    """Emit an ordered tree of named solids without swapping Boolean operands."""
    lines = ["partdown 2", 'part "Benchmark" {']
    serial = 0
    names = {}

    def emit(node, current=True):
        nonlocal serial
        serial += 1
        name = f"solid{serial}"
        names[id(node)] = name
        op = node.get("op")
        if op in ("union", "difference", "intersection"):
            left = emit(node["a"], current)
            right = emit(node["b"], False)
            call = f"{op}({left},{right})"
        elif op == "shell" and point_edges and current:
            # Shell openings refer to surviving cap names on the original sweep.
            base = node["a"]
            while base.get("op") in ("chamfer", "fillet"):
                base = base["a"]
            if "op" in base:
                raise Gap("shell requires an identifiable cap")
            emit(node["a"])
            call = cap_feature(base, node["feature"]).replace(
                "body0.", names[id(base)] + "."
            )
        elif op in ("fillet", "chamfer"):
            if not point_edges or not current:
                raise Gap("edge selection on a composite")
            emit(node["a"])
            f = node["feature"]
            if not f["points"] or f["size"] <= 0:
                raise Gap("nonuniform or invalid blend")
            witnesses = ",".join(map(vec, f["points"]))
            call = f"{op}(edges(at:[{witnesses}]),{num(f['size'])})"
        elif op is None or op == "transform":
            primitive = steps(node)[0][1]
            sketch, call = sweep(primitive, f"plan{serial}", "join")
            lines.append("  " + sketch)
        else:
            raise Gap("unsupported named operand")
        lines.append(f"  {name} = {call}")
        return name

    emit(shape)
    return "\n".join(lines + ["}", ""])


def program(shape, point_edges=False):
    try:
        return model(steps(shape))
    except NamedOperandRequired:
        return explicit_model(shape, point_edges)
    except Gap:
        if point_edges and shape.get("op") in (
            "fillet",
            "chamfer",
            "shell",
            "difference",
            "union",
            "intersection",
        ):
            return explicit_model(shape, True)
        raise


def build(shape, compiler, root, source=None, diagnostic=None, *, report_timeout=False):
    try:
        if source is None:
            source = program(shape, os.environ.get("UPPART_POINT_EDGES") == "1")
    except Gap as e:
        return {"unsupported": str(e)}
    path = root / "input.part"
    result = root / "output.step"
    result.unlink(missing_ok=True)
    path.write_text(source)
    try:
        proc = subprocess.run(
            [compiler, "build", path, "-o", result],
            timeout=60,
            capture_output=True,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"timeout" if report_timeout else "failed": "compiler timeout"}
    if proc.returncode != 0:
        error = proc.stderr.decode(errors="replace").replace(str(root) + "/", "")[:400]
        msg = error.partition("input.part:")[2].strip()
        if proc.returncode == 1 and not result.exists():
            if msg.startswith(
                (
                    "expected positive length",
                    "expected positive sweep depth",
                    "kernel: invalid input:",
                    "invalid number of vertices or corner radii",
                    "unsupported: the region crosses itself",
                )
            ):
                return {"invalid": msg}
            if msg.startswith("unsupported:"):
                return {"unsupported": msg}
            if diagnostic is not None and (reply := diagnostic(msg)):
                return reply
        return {"failed": error or f"compiler exit {proc.returncode}"}
    if not result.is_file():
        return {"failed": "no STEP output"}
    return {"path": str(result)}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        occt = os.environ.get("PARTDOWN_OCCT_POINTS") == "1"
        if occt:
            from occt_points import classify

        for index, line in enumerate(sys.stdin):
            try:
                request = json.loads(line)
                if occt and "classify_step" in request:
                    answer = classify(request["classify_step"], request["points"])
                else:
                    answer = build(request, sys.argv[1], Path(directory))
                    if occt and "path" in answer:
                        # A later query can refer back to any earlier solid.
                        saved = Path(directory) / f"{index}.step"
                        Path(answer["path"]).rename(saved)
                        answer["path"] = str(saved)
            except Exception as exc:  # noqa: BLE001 - relay worker errors as runner crashes
                answer = {"error": repr(exc)}
            print(json.dumps(answer), flush=True)
