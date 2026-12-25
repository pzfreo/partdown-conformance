"""Recover a double-knot roof by projecting a tilted two-span loft."""
from math import dist
from families import imported, projected_edges
from families.followup import add_tool, require
from families.sewing import unit
from solids import dot
from translate import num, vec
from worker import Program, rules, source


def cutter(scale):
    # y = z - 0.4x + constant. The section's three secant slopes
    # 0.05, 0.05, 0.35 give equal squared speeds 1+m²+(m-0.4)².
    x = unit([1,-0.4,0])
    z = unit([-0.4,-1,1])
    y = rules.cross(z,x)
    f = dict(x=x,y=y,z=z,origin=[0,40*scale,0])
    travel = [0,-80*scale,0]
    def profile(shift):
        def lift(a,b):
            p=[scale*a,scale*(b-0.4*a)+shift,scale*b]
            return [dot(p,x),dot(p,y)]
        pts=[lift(a,b) for a,b in [(-5,2.75),(0,3),(5,3.25),(10,5),
                                   (15,6.75),(20,7),(25,7.25)]]
        lengths=[dist(a,b) for a,b in zip(pts,pts[1:])]
        require(max(lengths)-min(lengths)<1e-10)
        return ('path('+vec(pts[0])+',spline(['+','.join(map(vec,pts[1:4]))+']),'
                'spline(['+','.join(map(vec,pts[4:]))+']),line('+vec(lift(25,16))+'),'
                'line('+vec(lift(-5,16))+'))')
    tool=('partdown 2\npart "Roof tool" {\n'
          '  sketch base on xy(0) { lower = '+profile(0)+' }\n'
          '  sketch cap on xy('+num(dot(travel,z))+') { upper = '+profile(travel[1])+' }\n'
          '  block = loft([base,cap])\n}\n')
    return f,tool


def blank(scale):
    f,tool=cutter(scale)
    stock=source(dict(kind="box",size=[20*scale,20*scale,9*scale],
                      frame=dict(origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1])))
    return Program(imported.attach(stock,dict(frame=f),tool),tool)


def render(req):
    op=req.get("op")
    if op in ("fillet","chamfer"):
        data=req["feature"]
        require(data["act"]==op and data["size"]>0)
        point,=data["points"]
        body=render(req["a"])
        text=body[:-2]+f'  treatment = {op}(edges(near: {vec(point)}),{num(data["size"])})\n}}\n'
        return Program(text,body.tool,*body.additional.values())
    if op=="difference" and req["a"].get("kind")=="slab":
        body=render(req["a"])
        require(req["b"]["kind"]=="box")
        return Program(add_tool(body,req["b"],True),body.tool)
    if req.get("kind")=="slab":
        require(req["frame"]==dict(origin=[0,0,0],x=[1,0,0],y=[0,1,0],z=[0,0,1]))
        require(req["size"]==[20,20] and req["knots_u"]==[0]*4+[.5,.5]+[1]*4)
        require(req["knots_v"]==[0]*4+[1]*4)
        require(req["heights"]==[[v]*4 for v in [3,3,3,7,7,7]])
        return blank(1)
    return projected_edges.render(req)
