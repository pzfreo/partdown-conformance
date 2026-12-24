"""Optional live translation. The protocol sends modelling requests only."""

import json
import re
import sys
import tempfile
from pathlib import Path

from generate import base, edit_call
from live_build import build
from translate import Gap, num, sweep, vec, tools_for
from curves import precision


def source(node, root):
    op = node.get("op")
    if op == "read":
        (root / "exchange.step").write_bytes(node["text"].encode())
        sew = ",sew:" + num(node["sew"]) if "sew" in node else ""
        return f'partdown 2 part "Input" {{\n  initial = readStep("exchange.step"{sew})\n}}\n'
    if op in (None, "many"):
        return base(node)
    if op == "union":
        image = node["b"]
        if image.get("op") == "transform" and image["a"] == node["a"]:
            # affine_join applies the matrix to a copy of the current solid.
            return source(
                dict(
                    op="direct",
                    a=node["a"],
                    action="affine_join",
                    points=[],
                    values=[x for row in image["matrix"] for x in row],
                ),
                root,
            )
    if op in ("union", "difference", "intersection"):
        if not has_history(node):
            return base(node)
        if has_history(node["b"]):
            raise Gap("edited right operand")
    lines = source(node["a"], root).splitlines()[:-1]
    name = f"step{len(lines)}"
    if op == "direct":
        points = ",".join(map(vec, node["points"]))
        call = (
            f"directEdit({node['action']},at:[{points}],values:{vec(node['values'])})"
        )
    elif op == "transform":
        call = edit_call(dict(act="affine", points=[], matrix=node["matrix"]))
    elif op == "shell":
        call = edit_call(node["feature"])
    elif op in ("fillet", "chamfer"):
        points = ",".join(map(vec, node["feature"]["points"]))
        if not points:
            raise Gap("empty point selection")
        call = f"{op}(edges(at:[{points}]),{num(node['feature']['size'])})"
    elif op in ("union", "difference", "intersection"):
        act = {"union": "join", "difference": "cut", "intersection": "intersection"}[op]
        for action, tool in tools_for(act, node["b"]):
            if "op" in tool:
                raise Gap("composite tool after an edit")
            name = f"step{len(lines)}"
            try:
                sketch, call = sweep(tool, "plan_" + name, action)
                lines.append("  " + sketch)
            except Gap:
                if action != "join":
                    raise
                call = precision(tool)
            lines.append(f"  {name} = {call}")
        return "\n".join(lines + ["}", ""])
    else:
        raise Gap("unhandled operation " + op)
    lines.append(f"  {name} = {call}")
    return "\n".join(lines + ["}", ""])


def has_history(node):
    op = node.get("op")
    if op in ("union", "difference", "intersection"):
        return has_history(node["a"]) or has_history(node["b"])
    return op is not None


def diagnostic(message, request, text):
    # Only reached on the ordinary diagnostic exit code with no STEP output.
    # A topology validation failure is a kernel refusal (Failed), never Invalid.
    if request.get("op") in ("difference", "intersection"):
        last = text.splitlines()[-2].strip().split(" = ", 1)
        if (
            len(last) == 2
            and last[1].startswith("cut(")
            and message == (f"kernel: {last[0]}: boolean removed all material")
        ):
            return {"empty": True, "failed": message}
        if (
            len(last) == 2
            and last[1].startswith(request["op"] + "(")
            and message == "kernel: boolean removed all material"
        ):
            return {"check_prefix": True, "failed": message}
    if message.startswith("kernel: invalid result:"):
        return {"geometry_refused": message, "failed": message}
    if (
        message.startswith("invalid point edge finish ")
        and request.get("op") in ("fillet", "chamfer")
        and request["feature"]["size"] <= 0
    ):
        return {"invalid": message}
    if re.match(
        r"^(?:kernel: )?(?:invalid input:|\w+: (?:ambiguous edge|no edge) at |no (?:physical edge|trimmed face) at )",
        message,
    ):
        return {"invalid": message}
    return None


def run(request, cli, root, i):
    if request.get("reset"):
        for path in root.glob("*.step"):
            path.unlink()
        return True
    try:
        text = source(request, root)
    except Gap as exc:
        return {"unsupported": str(exc)}
    answer = build(
        request,
        cli,
        root,
        source=text,
        diagnostic=lambda msg: diagnostic(msg, request, text),
    )
    if answer.get("check_prefix"):
        # Named combinations report no operation name. Require the complete
        # preceding history to be exportable before attributing an empty set
        # to the final operation. Never infer emptiness from a generic failure.
        prefix = "\n".join(text.splitlines()[:-2] + ["}", ""])
        earlier = build(request, cli, root, source=prefix)
        if "path" in earlier:
            Path(earlier["path"]).unlink()
            return {"empty": True, "failed": answer["failed"]}
    if "path" in answer:
        dest = root / f"{i}.step"
        Path(answer["path"]).rename(dest)
        answer["path"] = str(dest)
    return answer


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for i, line in enumerate(sys.stdin):
            try:
                answer = run(json.loads(line), sys.argv[1], root, i)
            except Exception as exc:
                answer = {"error": repr(exc)}
            print(json.dumps(answer), flush=True)
