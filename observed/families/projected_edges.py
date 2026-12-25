"""Direct Partdown edge operations on projected periodic cubics."""
from math import dist
from families import projected
from families.followup import require,add_tool
from translate import num,vec
from worker import Program,source


def render(req):
    op=req.get("op")
    if op in ("fillet","chamfer"):
        data=req["feature"]
        require(data["act"]==op and data["size"]>0 and data["points"])
        body=render(req["a"])
        picks=" + ".join("edges(near: "+vec(point)+")" for point in data["points"])
        text=body[:-2]+f'  treatment = {op}({picks},{num(data["size"])})\n}}\n'
        return Program(text,body.tool,*body.additional.values())
    if op in ("difference","union") and req["a"].get("kind")=="box":
        box,lens=req["a"],req["b"]
        require(lens.get("op")=="intersection")
        left,right=source(box),render(lens)
        if op=="difference":
            return projected.remove(left,right)
        # Bound the intersection by the first operand's control hull.
        p=lens["a"]
        ctrl=p["profile"][0][0]["spline"]["ctrl"]
        r=1+max(dist(box["frame"]["origin"],[0]*3)+sum(box["size"]),
                dist(p["frame"]["origin"],[0]*3)+p["height"]+
                max(dist(q,[0,0]) for q in ctrl))
        return projected.remove(projected.block(r),projected.remove(projected.block(r+1),left,right))
    if op=="difference" and req["b"].get("kind")=="box":
        body=render(req["a"])
        return Program(add_tool(body,req["b"],True),body.tool,*body.additional.values())
    if req.get("kind")=="box":
        return source(req)
    return projected.render(req,True)
