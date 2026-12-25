"""Separate touching post feet, split spindle halves and round both shell rims."""

from families.contacts import append
from families.feet import contact, multiple
from families.followup import EPS, add_tool, require
from families.imported import filename
from families.pivot import path
from solids import local, resize, shifted
from translate import num, place, vec
from worker import Program, rules, source


def feet(req):
    if req["op"]=="difference":
        body = feet(req["a"])
        return Program(add_tool(body,req["b"],True),body.tool,*body.additional.values())
    multiple(req)
    base = req["a"]
    ball,post = base["a"],base["b"]
    centre,R = ball["frame"]["origin"],ball["radius"]
    q = local(post,centre)
    f = post["frame"]
    sides,tools = {},[]
    for pt,r in zip(req["points"],req["values"],strict=True):
        p = local(post,pt)
        (i,j), = [(i,j) for i in (0,1) for j in (0,1)
                  if abs(p[i]-j*post["size"][i])<EPS]
        x = (1-2*j)*(j*post["size"][i]-q[i])
        u,_,_ = contact(R,x,r)
        sides[i,j] = x-u
        # Intersect the extended post with the complements of independent
        # spherical recesses. Each witness selects one complete circle.
        size = [8*R]*3
        size[i] = 4*R+x
        start = [a-4*R for a in q]
        if j:
            start[i] = post["size"][i]
        outside = dict(shifted(post,start),size=size)
        tool = append(source(outside),place(centre,f["y"],f["z"]),
                      path([0,-R],[0,R,R,0]),"cut({plan},axis:y,at:0)")
        tools.append(tool[:-2]+f"  rim = fillet(edges(near: {vec(pt)}),{num(r)})\n}}\n")
    text = source(resize(post,sides))[:-2]
    for i,tool in enumerate(tools):
        text += (f'  use side{i} = part("{filename(tool)}")\n'
                 f'  trim{i} = cut(import: side{i}, origin: place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]))\n')
    text = append(text+"}\n",place(centre,f["y"],f["z"]),
                  path([0,-R],[0,R,R,0]),"revolve({plan},axis:y,at:0)")
    return Program(text,*tools)


def spindle(p,d):
    f = p["frame"]
    support = place(f["origin"],[-x for x in f["y"]],f["x"])
    a,b = p["major"],p["minor"]
    require(b+d>a>b>0)
    reach = a+b+d+1
    lines = ['partdown 2','part "Two spindle halves" {']
    for j in (0,1):
        mask = rules.rect(reach,reach,reach/2,(j-.5)*reach)
        lines.extend([f"  sketch plan{j} on {support} {{",
                      f"    disk{j} = "+rules.circle(b,a,0),
                      f"    grown{j} = offset(disk{j},{num(d)})",
                      f"    window{j} = {mask}",
                      f"    half{j} = grown{j} & window{j}","  }",
                      f"  turn{j} = revolve(plan{j},axis:y,at:0)"])
    return "\n".join(lines+["}",""])


def cup(req,stock):
    p = req["a"]["a"]
    f = req["a"]["feature"]
    t,r = req["feature"]["size"],f["size"]
    pt, = f["points"]
    x,y,z = local(p,pt)
    require(p["kind"]=="extrude" and 0<t<r and abs(y)+abs(z)<EPS)
    top, = req["feature"]["points"]
    require(abs(local(p,top)[2]-p["height"])<EPS)
    inside = shifted(p,[x,t,t])["frame"]["origin"]
    return (stock(p)[:-2]+f"  openCup = shell(open:body0.top,wall:{num(t)})\n"
            +f"  outer = fillet(edges(near: {vec(pt)}),{num(r)})\n"
            +f"  inner = fillet(edges(near: {vec(inside)}),{num(r-t)})\n}}\n")
