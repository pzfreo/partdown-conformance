"""Exercise the optional reader through the worker, including an earlier solid."""

import json
import os
import subprocess
import sys

from test_named import box


def main(compiler):
    with subprocess.Popen(
        [sys.executable, "-B", "tools/live_build.py", compiler],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env=dict(os.environ, PARTDOWN_OCCT_POINTS="1"),
    ) as worker:

        def request(payload):
            print(json.dumps(payload), file=worker.stdin, flush=True)
            answer = json.loads(worker.stdout.readline())
            assert "error" not in answer, answer
            return answer

        first = request(box(0, 10))["path"]
        second = request(box(20, 10))["path"]
        assert first != second
        points = [[5, 5, 5], [25, 5, 5], [10, 5, 5]]
        for path, expected in [(first, "iob"), (second, "oio")]:
            assert request({"classify_step": path, "points": points}) == {
                "states": expected
            }


if __name__ == "__main__":
    main(sys.argv[1])
