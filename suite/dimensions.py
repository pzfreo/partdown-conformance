"""Opt-in B18 dimension probes. Only a specific invalid-input diagnostic qualifies."""
import json
import os
from math import tau

from protocol import serve
from replay import Replay


def prism(p):
    if not p.get("profile"):
        raise ValueError("missing profile")
    edges, = p["profile"]
    w,y = edges[0]["line"][1]
    x,d = edges[2]["line"][1]
    corners = [[0,0],[w,0],[w+x,d],[x,d],[0,0]]
    if y!=0 or min(w,d,p["height"])<=0 or edges != [{"line":corners[i:i+2]} for i in range(4)]:
        raise ValueError("expected a positive parallelogram prism")
    return w,d,p["height"]


def fillet_limit(stock, f):
    from math import hypot, isclose
    r = f["size"]
    points = f["points"]
    if stock["frame"] != dict(origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]):
        raise ValueError("expected the world frame")
    prefix = f"kernel: invalid input: a fillet of radius {r} whose ball"
    if stock["kind"]=="cylinder":
        x,y,z = points[0]
        if (len(points)==1 and z==stock["height"] and z>r>stock["radius"]>0
                and isclose(hypot(x,y),stock["radius"],rel_tol=1e-14)):
            return "Rim", prefix+"'s centre passes the axis of the circular edge it rolls round"
        raise ValueError("expected oversized rim")
    w,d,h = prism(stock)
    if len(points)==2:
        z = points[0][2]
        if stock["profile"][0][2]["line"][1][0]!=0 or points!=[[w,d,z],[0,d,z]] or not (0<z<h and w<2*r and r<d):
            raise ValueError("expected overlapping upright fillets")
        name,faces,gap = "Uprights","solid.edge_0_1 and solid.edge_0_3",w
    elif len(points)==12 and h<2*r:
        for i,edge in enumerate(stock["profile"][0]):
            (x,y),(u,v) = edge["line"]
            top,base,post = points[3*i:3*i+3]
            if post[:2]!=[x,y] or not 0<post[2]<h:
                raise ValueError("expected an upright edge")
            for (a,b,z),level in ((top,h),(base,0)):
                dx,dy = u-x,v-y
                t = ((a-x)*dx+(b-y)*dy)/(dx*dx+dy*dy)
                if z!=level or not 0<t<1 or hypot(a-x-t*dx,b-y-t*dy)>1e-12:
                    raise ValueError("expected the corresponding rim")
        name,faces,gap = "Plate","solid.end and solid.start",h
    else:
        raise ValueError("unregistered fillet")
    distance = str(int(gap)) if gap.is_integer() else str(gap)
    return name, prefix+f" does not fit between faces {faces}, parallel and {distance} apart"


def edit(p):
    stock = p["a"]
    f = p["feature"]
    op = p["op"]
    if op==f["act"]=="fillet" and stock["kind"] in ("extrude","cylinder"):
        return fillet_limit(stock,f)
    if f["act"]!=op or stock["kind"]!="box":
        raise ValueError("unregistered edit")
    point, = f["points"]
    w,d,h = stock["size"]
    r = f["size"]
    if stock["frame"] != dict(origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]) or min(w,d,h)<=0:
        raise ValueError("expected positive axis-aligned box")
    if op=="shell" and point==[w/2,d/2,h] and r>min(w/2,d/2,h):
        return "Shell", "kernel: invalid input: faces moved through each other: nothing of the solid is left"
    if op in ("fillet","chamfer") and point==[w,d,h/2] and r>min(w,d):
        return op.title(), "kernel: invalid input: a blend that takes a whole face"
    if op in ("fillet","chamfer"):
        if point==[w,d,h/2] and r<0:
            return "Negative size", "invalid edge finish edit"
        if point==[w/2,d/2,h] and 0<r<min(w,d,h):
            return op.title()+" off edge", "kernel: edit: no edge at "+str(point)
    raise ValueError("unregistered box edit")


def dimension(p):
    if p.get("op") in ("shell","fillet","chamfer"):
        return edit(p)
    if p.get("kind") == "box":
        w,d,h = p["size"]
        if min(w,d,h)>0:
            return "Stock", None
        if w > 0 and (d <= 0 < h or h <= 0 < d):
            return "Box extent", "expected positive length" if d <= 0 else "expected positive sweep depth"
    crossing = "kernel: invalid input: revolve axis crosses the profile"
    if p.get("kind") == "torus" and 0 < p["major"] < p["minor"]:
        return "Spindle torus", crossing
    if p.get("kind") == "revolve" and p["angle"] == tau:
        path, = p["profile"]
        w = path[0]["line"][1][0]
        corners = [[-1,0],[w,0],[w,w],[-1,w],[-1,0]]
        if w > 0 and path == [{"line": corners[i:i+2]} for i in range(4)]:
            return "Crossing meridian", crossing
    if p.get("kind") == "cylinder":
        r, h = p["radius"], p["height"]
        if r>0 and h>0:
            return "Stock", None
        if r <= 0 < h:
            return "Cylinder radius", "expected positive length"
        if h == 0 < r:
            return "Cylinder height", "expected positive sweep depth"
    if p.get("kind") == "extrude" and p["height"] > 0:
        prism(p)
        return "Stock", None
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
    if "op" in p:
        from translate import vec
        stock = render(p["a"])
        f = p["feature"]
        if p["op"]=="shell":
            action = f'shell(open:solid.top,wall:{num(f["size"])})'
        else:
            picks = " + ".join(f"edges(near: {vec(q)})" for q in f["points"])
            action = f'{p["op"]}({picks},{num(f["size"])})'
        return stock[:-2]+f"  edit = {action}\n}}\n"
    f = p["frame"]
    plane = place(f["origin"], f["z"], f["x"])
    if p["kind"] in ("torus", "revolve"):
        plane = place(f["origin"], [-x for x in f["y"]], f["x"])
        if p["kind"] == "torus":
            region = f'circle(r:{num(p["minor"])},center:[{num(p["major"])},0])'
        else:
            from translate import vec
            points = [vec(e["line"][0]) for e in p["profile"][0]]
            region = "polygon([" + ",".join(points) + "])"
        return ('partdown 2\npart "Meridian" {\n'
                f'  sketch profile on {plane} {{ section = {region} }}\n'
                '  solid = revolve(profile,axis:y,at:0)\n}\n')
    if p["kind"] == "box":
        w,d,h = p["size"]
        region = f"rect({num(w)},{num(d)},center:[{num(w/2)},{num(d/2)}])"
    elif p["kind"] == "cylinder":
        region = f'circle(r:{num(p["radius"])})'
    elif p["height"]>0 and p["profile"][0][2]["line"][1][0]!=0:
        from translate import vec
        region = "polygon(["+",".join(vec(e["line"][0]) for e in p["profile"][0])+"])"
    else:
        w,d = p["profile"][0][1]["line"][1]
        region = f"rect({num(w)},{num(d)},center:[{num(w/2)},{num(d/2)}])"
    if p["kind"] != "box":
        h = p["height"]
    return ('partdown 2\npart "Dimension" {\n'
            f'  sketch profile on {plane} {{ section = {region} }}\n'
            f'  solid = extrude(profile,{num(h)})\n}}\n')


def classify(answer, required, recording):
    if set(answer) in ({"timeout"}, {"crash"}, {"unsupported"}, {"path"}):
        return answer
    if required is None:
        return {"unsupported":"base solid did not build"}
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
