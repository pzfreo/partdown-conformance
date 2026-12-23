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
        ids.write_text("box-box-02fad487a9843fd9\n")
        wrapper = root / "mutate"
        wrapper.write_text("""#!/usr/bin/env python3
import os, sys
from pathlib import Path
src = Path(sys.argv[2])
src.write_text(src.read_text().replace(',outside:true', ''))
os.execvp(os.environ['REAL_CLI'], [os.environ['REAL_CLI'], *sys.argv[1:]])
""")
        wrapper.chmod(0o700)
        for name, cli in [("correct", compiler), ("wrong", wrapper)]:
            output = root / name
            subprocess.run(
                [adapter, cli, ids, "1", output],
                check=True,
                env=dict(os.environ, REAL_CLI=compiler),
            )
            case = json.loads(output.read_text())["cases"][0]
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
            else:
                assert case["outcome"] == "fail" and failed
                assert all(op["outcome"] == "done" for op in case["ops"]), case["ops"]


if __name__ == "__main__":
    control(sys.argv[1], "target/release/partdown-original")
