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
            if isinstance(text, worker.MeshProgram):
                text.write_tool(self.folder)
                step["mesh"] = text.filename
            if isinstance(text, worker.Program):
                text.write_tool(self.folder)
                step["tool"] = text.filename
                if text.additional:
                    step["additional_tools"] = list(text.additional)
        self.steps.append(step)

    convert = None
    render = None

    def build(self, request, root, i):
        answer = worker.run(
            request,
            sys.argv[1],
            root,
            i,
            self.convert,
            record=self.record,
            render=self.render,
        )

        # Direct trials distinguish missing source from a compiler declining
        # a complete program. The standalone driver reports the latter as
        # a refusal, including CLI diagnostics beginning with "unsupported:".
        if (os.getenv("PARTDOWN_COVERAGE_TRIAL") == "direct"
                and "unsupported" in answer and "file" in self.steps[-1]):
            return {"failed": answer["unsupported"]}
        return answer

    def finish(self):
        save(
            self.folder / "index.json", {"case": self.folder.name, "steps": self.steps}
        )


if __name__ == "__main__":
    pilot = os.getenv("PARTDOWN_FAMILY_PILOT")
    if not __debug__ or pilot not in (None, "rims"):
        raise ValueError("use the default translator with assertions enabled")
    if pilot == "rims":
        from families.rim_models import convert

        Recorder.convert = staticmethod(convert)
    if os.getenv("PARTDOWN_SECTIONS_TRIAL") == "1":
        from families.sections import render

        Recorder.render = staticmethod(render)
    if os.getenv("PARTDOWN_HEALING_TRIAL") == "1":
        from families.healing import render

        Recorder.render = staticmethod(render)
    if os.getenv("PARTDOWN_CONTACTS_TRIAL") == "1":
        from families.contacts import render

        Recorder.render = staticmethod(render)
    if os.getenv("PARTDOWN_COVERAGE_TRIAL") == "direct":
        from direct.operations import render

        Recorder.render = staticmethod(render)
    elif os.getenv("PARTDOWN_COVERAGE_TRIAL"):
        from families.followup import render

        Recorder.render = staticmethod(render)
    if os.getenv("PARTDOWN_EXCHANGE")=="read":
        from exchange.reader import render

        Recorder.render = staticmethod(render)
    serve(Recorder)
