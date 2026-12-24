"""Recording is the only suite worker that needs the live translator."""

import os
from pathlib import Path
import sys
from protocol import digest, operation, save, serve

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "observed"))
import worker  # noqa: E402


class Recorder:
    def __init__(self, folder):
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)
        self.steps = []
        self.files = {}

    def record(self, request, text, reason):
        key = digest(request)
        op = operation(request)
        step = {"request": key, "op": op}
        if text is None:
            step["unsupported"] = reason or "no audited translation"
        else:
            if key not in self.files:
                name = f"{len(self.files) + 1:02}-{op}.part"
                self.files[key] = name
                (self.folder / name).write_text(text)
            elif (self.folder / self.files[key]).read_text() != text:
                raise ValueError("inconsistent translation")
            step["file"] = self.files[key]
        self.steps.append(step)

    def build(self, request, root, i):
        return worker.run(request, sys.argv[1], root, i, record=self.record)

    def finish(self):
        save(
            self.folder / "index.json", {"case": self.folder.name, "steps": self.steps}
        )


if __name__ == "__main__":
    if not __debug__ or os.getenv("PARTDOWN_FAMILY_PILOT"):
        raise ValueError("use the default translator with assertions enabled")
    serve(Recorder)
