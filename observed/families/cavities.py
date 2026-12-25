"""Round an enclosed tool cavity and clip it to stock. Trim elliptical horns."""
from math import dist, pi, sqrt

from families import adjoining, near_edges, oval_edges, placed_rims
from families.contacts import append
from families.followup import add_tool, require
from families.separated import clip
from rounds import sweep
from solids import shifted
from translate import num, place, vec
from worker import append_cut, rules, source, validate

ELLIPSE = "ellipse(8,18,center:[-4,0])"


def check(text):
    if "  lower = " in text:
        for name in ("lower","upper"):
            line, = [s for s in text.splitlines(True) if s.startswith("  "+name+" = ")]
            match = near_edges.FINISH.fullmatch(line.replace(name,"finish"))
            assert match and float(match[1]) > 0
            text = text.replace(line,"")
        validate(text)
    elif "ellipse(" in text:
        line, = [s for s in text.splitlines(True) if "ellipse(" in s]
        assert line == "    r1_0 = "+ELLIPSE+"\n" or line == "    r0_0 = "+ELLIPSE+"\n"
        validate(text.replace(line,""))
    else:
        placed_rims.validate_finish(text)


def cavity(p, stock, outline, masks, length, lead, w, h, r):
    f = p["frame"]
    reach = 2*(length+w+h+dist(f["origin"],stock["frame"]["origin"])+
               sum(stock.get("size",[]))+stock.get("height",0)+stock.get("radius",0))
    text = source(dict(kind="box",frame=shifted(p,[-reach]*3)["frame"],size=[2*reach]*3))
    normal = [-v for v in f["y"]]
    plane = place(f["origin"],normal,f["x"])
    text = append_cut(text,plane,outline,2*h,-h)
    for name,y in (("lower",-h),("upper",h)):
        pt = shifted(p,[-w,y,lead/2])["frame"]["origin"]
        text = text[:-2]+f"  {name} = fillet(edges(near: {vec(pt)}),{num(r)})\n}}\n"
    fill = place(shifted(p,[0,2*h,0])["frame"]["origin"],normal,f["x"])
    for mask in masks:
        text = append(text,fill,mask,"extrude({plan},"+num(4*h)+")")
    return clip(text,stock,4*reach)


def horn(p, other=None, op=None, reverse=False):
    edges, = p["profile"]
    require(len(edges)==4)
    pts = [[0,0],[0,-9],[4,-9],[8,-9],[8,0],[8,9],[4,9],[0,9],[0,0]]
    for i,e in enumerate(edges):
        oval_edges.conic(e,*pts[2*i:2*i+3],sqrt(.5))
    f = p["frame"]
    t = p["angle"]
    require(t in (pi/2,pi,3*pi/2))
    subtract = reverse and op=="difference"
    R = 40
    if other:
        require(other["kind"]=="box")
        R += sum(other["size"])+dist(f["origin"],other["frame"]["origin"])
    g = dict(f,x=[(x-y)/sqrt(2) for x,y in zip(f["x"],f["y"])],
             y=[(x+y)/sqrt(2) for x,y in zip(f["x"],f["y"])])
    if subtract:
        text = source(dict(kind="box",frame=shifted(p,[-R]*3)["frame"],size=[2*R]*3))
        support = place(g["origin"],[-v for v in g["y"]],g["x"])
        text = append(text,support,ELLIPSE,"cut({plan},axis:y,at:0)")
    else:
        text = sweep(dict(p,frame=g),ELLIPSE,True)
    masks = [rules.rect(R,R,R/2,-R/2)] if t>pi else [rules.rect(2*R,R,0,-R/2)]
    if t<pi:
        masks.append(rules.rect(R,2*R,-R/2,0))
    for mask in masks:
        if subtract:
            plane = place(shifted(p,[0,0,-R])["frame"]["origin"],f["z"],f["x"])
            text = append(text,plane,mask,"extrude({plan},"+num(2*R)+")")
        else:
            text = append_cut(text,place(f["origin"],f["z"],f["x"]),mask,2*R,-R)
    if other is None:
        return text
    if subtract or op=="intersection":
        return clip(text,other,4*R)
    return add_tool(text,other,op=="difference")


def render(req):
    op = req.get("op")
    if req.get("kind")=="revolve":
        text = horn(req)
    elif op=="difference" and req["b"].get("kind")=="sweep":
        text = adjoining.build(req["b"],req["a"],op,True,cavity)
    elif op in ("union","intersection","difference") and any(
            req[k].get("kind")=="revolve" for k in ("a","b")):
        reverse = req["b"].get("kind")=="revolve"
        p,q = (req["b"],req["a"]) if reverse else (req["a"],req["b"])
        text = horn(p,q,op,reverse)
    else:
        text = adjoining.render(req)
    check(text)
    return text
