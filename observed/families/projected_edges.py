"""Direct Partdown edge operations on projected periodic cubics."""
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
    if op=="difference" and req["b"].get("kind")=="box":
        body=render(req["a"])
        return Program(add_tool(body,req["b"],True),body.tool,*body.additional.values())
    if req.get("kind")=="box":
        return source(req)
    return projected.render(req,True)
