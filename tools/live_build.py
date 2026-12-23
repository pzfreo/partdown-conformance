"""Translate operation requests only. This worker never receives the suite's answers."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from translate import Gap, cap_feature, model, profile_blend, similarity, tools_for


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
        if "op" in a:
            raise Gap("edge selection on a composite")
        f = shape["feature"]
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
            raise Gap("composite right operand")
        result.append((action, tool))
    return result


def build(shape, compiler, root):
    try:
        source = model(steps(shape))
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
        return {"failed": "compiler timeout"}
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
        return {"failed": error or f"compiler exit {proc.returncode}"}
    if not result.is_file():
        return {"failed": "no STEP output"}
    return {"path": str(result)}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        for line in sys.stdin:
            try:
                answer = build(json.loads(line), sys.argv[1], Path(directory))
            except Exception as exc:  # noqa: BLE001 - relay worker errors as runner crashes
                answer = {"error": repr(exc)}
            print(json.dumps(answer), flush=True)
