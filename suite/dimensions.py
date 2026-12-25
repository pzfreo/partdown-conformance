"""Opt-in B18 dimension probes. Only a specific invalid-input diagnostic qualifies."""
import json
import os

from protocol import serve
from replay import Replay


def dimension(p):
    if p.get("kind") == "cylinder":
        r, h = p["radius"], p["height"]
        if r <= 0 < h:
            return "Cylinder radius", "expected positive length"
        if h == 0 < r:
            return "Cylinder height", "expected positive sweep depth"
    if p.get("kind") == "extrude" and p["height"] == 0:
        path, = p["profile"]
        w = path[0]["line"][1][0]
        corners = [[0, 0], [w, 0], [w, w], [0, w], [0, 0]]
        if w > 0 and path == [{"line": corners[i:i+2]} for i in range(4)]:
            return "Square depth", "expected positive sweep depth"
    raise ValueError("unregistered dimension request")


def render(p):
    from worker import num, place
    dimension(p)
    f = p["frame"]
    plane = place(f["origin"], f["z"], f["x"])
    if p["kind"] == "cylinder":
        region = f'circle(r:{num(p["radius"])})'
    else:
        w = p["profile"][0][0]["line"][1][0]
        region = f"rect({num(w)},{num(w)},center:[{num(w/2)},{num(w/2)}])"
    return ('partdown 2\npart "Dimension" {\n'
            f'  sketch profile on {plane} {{ section = {region} }}\n'
            f'  solid = extrude(profile,{num(p["height"])})\n}}\n')


def classify(answer, required, recording):
    if set(answer) in ({"timeout"}, {"crash"}, {"unsupported"}, {"path"}):
        return answer
    if recording:
        matched = answer == {"invalid": required}
    else:
        matched = answer == {"failed": f"error: input.part:{required}\n"}
    if matched:
        return {"invalid": required}
    # The judge must never interpret an unrelated refusal as a B18 pass.
    return {"unsupported": "unverified diagnostic: " + json.dumps(answer)}


class Probe:
    def __init__(self, folder):
        self.recording = os.environ["PARTDOWN_SUITE_MODE"] == "record"
        if self.recording:
            from record import Recorder
            self.worker = Recorder(folder)
            self.worker.render = render
        else:
            self.worker = Replay(folder)

    def build(self, request, root, i):
        _, required = dimension(request)
        answer = self.worker.build(request, root, i)
        return classify(answer, required, self.recording)

    def finish(self):
        self.worker.finish()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    serve(Probe)
