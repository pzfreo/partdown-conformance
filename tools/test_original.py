"""Exercise the original judge against a good export and a deliberately wrong one."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def control(compiler, adapter):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        ids = root / "control.ids"
        box = "box-box-02fad487a9843fd9"
        regressions = Path("original/edge-regression.ids").read_text().splitlines()
        assert len(set(regressions)) == len(regressions) == 54
        wrapper = root / "mutate"
        wrapper.write_text("""#!/usr/bin/env python3
import os, re, sys
from pathlib import Path
src = Path(sys.argv[2])
# Switch intersection to subtraction while preserving the tool interval.
src.write_text(re.sub(r',from:0,depth:([0-9.]+),outside:true',
                      lambda m: f',from:-{m[1]},depth:{m[1]}', src.read_text()))
os.execvp(os.environ['REAL_CLI'], [os.environ['REAL_CLI'], *sys.argv[1:]])
""")
        wrapper.chmod(0o700)
        for name, cli in [("correct", compiler), ("wrong", wrapper)]:
            selected = [box, *regressions] if name == "correct" else [box]
            ids.write_text("\n".join(selected) + "\n")
            output = root / name
            subprocess.run(
                [adapter, cli, ids, "1", output],
                check=True,
                env=dict(os.environ, REAL_CLI=compiler),
            )
            cases = json.loads(output.read_text())["cases"]
            assert sorted(c["id"] for c in cases) == sorted(selected)
            for c in cases:
                if c["id"] == box:
                    continue
                checks = [ch for ch in c["checks"] if ch["clause"] == "B45"]
                assert (
                    c["result"] == "1e-7"
                    and len(checks) == 2
                    and all(ch["ok"] for ch in checks)
                ), (c["id"], c.get("why"))
            case = next(c for c in cases if c["id"] == box)
            failed = sorted(
                {
                    c["clause"]
                    for c in case["checks"]
                    if not c["ok"] and c.get("ran", True)
                }
            )
            print(name, case["outcome"], case["result"], failed)
            if name == "correct":
                assert case["result"] == "1e-7"
                print("54 edge regressions passed all 108 B45 checks")
            else:
                assert case["outcome"] == "fail" and failed
                assert all(op["outcome"] == "done" for op in case["ops"]), case["ops"]


if __name__ == "__main__":
    control(sys.argv[1], "target/release/partdown-original")
