"""Circular sections at the axis and through prismatic stock."""
from math import dist, hypot, pi, sqrt, tau

from families.contacts import append
from families.followup import EPS, add_tool, at, require
from families.pivot import path
from rounds import sweep
from solids import local
from translate import place
from worker import append_cut, rules, source


def dome(p,f):
    require(p["kind"]=="cylinder")
    R,h = p["radius"],p["height"]
    pt, = f["points"]
    x,y,z = local(p,pt)
    require(abs(z-h)+abs(hypot(x,y)-R)<EPS and h>R>0)
    # rolling::rim_takes_the_whole_end allows the limiting hemisphere
    # only when the difference is inside Springcraft's ten-epsilon band.
    require(0 <= R-f["size"] <= 1e-6)
    k = R/sqrt(2)
    return sweep(p,path([0,0],[R,0],[R,h-R],[0,h,k,h-R+k]),True)


def spindle(p,block=None,op=None,reverse=False,region=None):
    (curve,chord), = p["profile"]
    a = curve["arc"]
    c,r = a["center"],a["radius"]
    require(p["angle"]==tau and c[1]==0 and 0<abs(c[0])<r)
    h = sqrt(r*r-c[0]*c[0])
    require(chord["line"]==[[0,h],[0,-h]] and a["sweep"]>0 and
            dist(at(c,r,a["start"]),[0,-h])<EPS and
            dist(at(c,r,a["start"]+a["sweep"]),[0,h])<EPS)
    # Split at maximum radius and express the axis contacts exactly.
    t = a["sweep"]/4
    shape = path([0,-h],[c[0]+r,0,*at(c,r,-t)],[0,h,*at(c,r,t)])
    if region is not None:
        shape = region(c[0], r)
    f = p["frame"]
    if reverse and op=="difference":
        support = place(f["origin"],[-x for x in f["y"]],f["x"])
        return append(source(block),support,shape,"cut({plan},axis:y,at:0)")
    text = sweep(p,shape,True)
    if not block:
        return text
    require(block["kind"]=="box")
    if op!="intersection":
        return add_tool(text,block,op=="difference")
    g = block["frame"]
    plane = place(g["origin"],g["z"],g["x"])
    w,d,height = block["size"]
    reach = dist(f["origin"],g["origin"])+2*r+sum(block["size"])
    bound = rules.rect(2*reach,2*reach,0,0)
    text = append_cut(text,plane,bound,reach)
    text = append_cut(text,plane,bound,reach,-(height+reach))
    return append_cut(text,plane,(bound,"-",rules.rect(w,d,w/2,d/2)),height,-height)


def intersection(plate,pin):
    require(pin["kind"]=="cylinder" and dist(plate["frame"]["z"],pin["frame"]["z"])<EPS)
    x,y,z = local(plate,pin["frame"]["origin"])
    r = pin["radius"]
    if plate["kind"]=="box":
        w,d,h = plate["size"]
        require(0<x<r and x+r<w and r<y<d-r)
        # The wall cuts off a circular segment. The closing chord is x=0.
        half = sqrt((r-x)*(r+x))
        region = rules.arc([0,y-half],[0,y+half],[x+r,y])
        plate = dict(plate,height=h)
    else:
        outer,(hole,) = plate["profile"]
        h = plate["height"]
        bore = hole["arc"]
        require(bore["center"]==[0,0] and abs(bore["sweep"])==tau and hypot(x,y)<EPS)
        require([e["line"][0] for e in outer]==[[-6,-6],[6,-6],[6,6],[-6,6]])
        require(bore["radius"]<r<6)
        region = (rules.circle(r,0,0),"-",rules.circle(bore["radius"],0,0))
    require(z<0<h<z+pin["height"])
    return sweep(plate,region)


def render(req):
    op = req.get("op")
    if op=="fillet":
        return dome(req["a"],req["feature"])
    if req.get("kind")=="revolve":
        return spindle(req)
    if op in ("union","difference","intersection"):
        for key,other in (("a","b"),("b","a")):
            if req[key].get("kind")=="revolve":
                return spindle(req[key],req[other],op,key=="b")
            if op=="intersection" and req[key].get("kind")=="cylinder":
                return intersection(req[other],req[key])
    return source(req)
