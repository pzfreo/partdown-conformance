"""Shared request identity and one-thread Springcraft session boundaries."""

from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import tempfile


def redacted(value):
    if isinstance(value, list):
        return [redacted(v) for v in value]
    if isinstance(value, dict):
        return {
            k: "<step>"
            if isinstance(v, str)
            and (
                k in ("step", "classify_step")
                or (k == "text" and value.get("op") in ("read", "sew", "read_step"))
                or v.lstrip().startswith("ISO-10303-21;")
            )
            else redacted(v)
            for k, v in value.items()
        }
    return value


def digest(request):
    if os.getenv("PARTDOWN_EXCHANGE")=="read" and request.get("op") in ("fillet","chamfer"):
        request = dict(request, stock_digest=digest(request["a"]))
    if os.getenv("PARTDOWN_EXCHANGE")=="read" and request.get("op")=="read":
        # Replay must bind the program to the actual STEP payload, even
        # though the source text itself stays out of the request log.
        request = dict(request, step_sha256=sha256(request["text"].encode()).hexdigest())
    return sha256(
        json.dumps(redacted(request), sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def operation(request):
    return request.get("action") or request.get("op") or request["kind"]


def save(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
    tmp.replace(path)


def serve(factory):
    ids = os.environ["PARTDOWN_ORDER"].splitlines()
    cases = Path(os.environ["PARTDOWN_CASES"])
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        position = 0
        case = None
        for i, line in enumerate(sys.stdin):
            request = json.loads(line)
            if not ids:
                # Calibration has its own kernel and no case files.
                answer = {"unsupported": "no program recorded"}
            else:
                if case is None:
                    case = factory(cases / ids[position])
                if request.get("reset"):
                    case.finish()
                    position += 1
                    case = None
                    for step in root.glob("*.step"):
                        step.unlink()
                    answer = True
                else:
                    answer = case.build(request, root, i)
            print(json.dumps(answer), flush=True)
        if position != len(ids) or case is not None:
            raise RuntimeError("incomplete reset sequence")
        if ids:
            save(Path(os.environ["PARTDOWN_RECEIPT"]), ids)
