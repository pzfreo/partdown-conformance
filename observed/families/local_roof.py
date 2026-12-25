"""Use a native loft cut for the two feature names at the roof intersection."""
from families import imported, projected, ridge
from families.followup import add_tool, require
from solids import local
from translate import num, place, vec
from worker import Program, source


def finish(req):
    # The top is a single C1 graph over X. The through cut's only
    # interface with it is the full convex chain along y=10.
    feature = req["feature"]
    point, = feature["points"]
    op = req["op"]
    require(op==feature["act"] and op in ("fillet","chamfer"))
    cut = req["a"]
    require(cut["op"]=="difference" and cut["a"]["kind"]=="slab")
    ridge.render(cut["a"])  # Validates the entire input net and placement.
    box = cut["b"]
    require(box["kind"]=="box" and box["size"]==[22,11,11])
    require(box["frame"]==dict(origin=[-1,10,-1],x=[1,0,0],y=[0,1,0],z=[0,0,1]))
    x,y,z = point
    h = 3+2*(x/10)**3 if x<=10 else 7-2*((20-x)/10)**3
    require(0<x<20 and y==10 and abs(h-z)<1e-10 and feature["size"]>0)
    f,loft = ridge.cutter(1)
    def support(height):
        o = local(dict(frame=f),[0,0,height])
        return place(o,[f[k][2] for k in "xyz"],[f[k][0] for k in "xyz"])
    sections = "\n".join(loft.splitlines()[2:4])
    part=('partdown 2\npart "Roof chain" {\n'
          f'  sketch foot on {support(0)} {{ outline = rect(20,20,center:[10,10]) }}\n'
          '  stock = extrude(foot,9)\n'+sections+'\n'
          '  roof = cut(loft: [base,cap])\n'
          f'  sketch endplan on {support(10)} {{ area = rect(22,11,center:[10,15.5]) }}\n'
          '  trim = cut(endplan,depth:11)\n'
          f'  treatment = {op}(edges(roof,trim,convex),{num(feature["size"])})\n}}\n')
    # Restore world coordinates with the inverse placement of the tool.
    # Both enclosing cubes strictly contain the full uncut 20 × 20 × 9 blank.
    outside = Program(imported.attach(projected.block(30),dict(frame=f),part),part)
    return projected.remove(projected.block(25),outside)


def render(req):
    op=req.get("op")
    if op in ("fillet","chamfer"):
        a=req["a"]
        if a.get("op")=="difference" and a["a"].get("kind")=="slab":
            return finish(req)
        f=req["feature"]
        require(f["act"]==op and f["size"]>0)
        point,=f["points"]
        body=render(a)
        text=body[:-2]+f'  treatment = {op}(edges(near: {vec(point)}),{num(f["size"])})\n}}\n'
        return Program(text,body.tool,*body.additional.values())
    if op=="intersection" or (op=="union" and "spline" in req["a"]["profile"][0][0]):
        return projected.render(dict(req,a=req["b"],b=req["a"]),True)
    if op in ("union","difference") and req["a"].get("kind")=="extrude":
        a,b=req["a"],req["b"]
        require(all("line" in e for e in a["profile"][0]))
        body=projected.prism(b,True)
        if op=="difference":
            return projected.remove(source(a),body)
        return Program(add_tool(body,a,False),body.tool,*body.additional.values())
    if req.get("kind")=="extrude" and "line" in req["profile"][0][0]:
        return source(req)
    return ridge.render(req)
