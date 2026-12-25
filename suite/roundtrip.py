"""Record or replay ordinary builds, then read the exact STEP returned to the judge."""
import os
from pathlib import Path

from protocol import serve


def render(request):
    from worker import num, place
    from translate import vec
    from families.pivot import path
    from families.followup import require

    if request.get("op")=="fillet":
        f = request["feature"]
        require(f["act"]=="fillet" and f["size"]>0)
        stock = render(request["a"])
        picks = " + ".join("edges(near: "+vec(q)+")" for q in f["points"])
        return stock[:-2]+f'  corners = fillet({picks},{num(f["size"])})\n}}\n'
    require(request.get("kind")=="extrude")
    edges, = request["profile"]
    require(all("line" in e for e in edges))
    points = [e["line"][0] for e in edges]
    require([e["line"][1] for e in edges]==points[1:]+points[:1])
    f = request["frame"]
    plane = place(f["origin"],f["z"],f["x"])
    return ('partdown 2\npart "Round trip" {\n'
            f'  sketch base on {plane} {{ outline = {path(*points)} }}\n'
            f'  stock = extrude(base,{num(request["height"])})\n}}\n')


class Chain:
    def __init__(self, folder):
        self.export = None
        self.read = False
        if os.environ["PARTDOWN_SUITE_MODE"]=="record":
            from record import Recorder
            self.worker = Recorder(folder)
            self.worker.render = render
        else:
            from replay import Replay
            self.worker = Replay(folder)

    def build(self, request, root, i):
        if request.get("op")=="read":
            if self.read or self.export is None:
                return {"crash":"expected one read after a successful fillet"}
            data = request["text"].encode()
            if data!=self.export.read_bytes():
                return {"crash":"round-trip payload differs from the fillet export"}
            # The Rust adapter runs a fresh reader on this copy. Do not
            # use the cached solid or translate its original recipe again.
            dest = root/f"read-{i}.step"
            dest.write_bytes(data)
            self.read = True
            return {"path":str(dest)}
        reply = self.worker.build(request,root,i)
        if request.get("op")=="fillet" and "path" in reply:
            self.export = Path(reply["path"])
        return reply

    def finish(self):
        if self.export is not None and not self.read:
            raise ValueError("missing round trip after successful fillet")
        self.worker.finish()


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    serve(Chain)
