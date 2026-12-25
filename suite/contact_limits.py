"""Overlapping turns and bevel contact lines beyond the stock."""
from math import tau
from rolling import WORLD


def applies(req):
    return req.get("kind")=="screw" or req.get("action") in ("chamfer_two","chamfer_distances")


def check(ok):
    if not ok:
        raise ValueError("unregistered contact condition")


def diagnostic(req):
    if req.get("kind")=="screw":
        check(req["frame"]==WORLD and req["angle"]==2*tau)
        edges,=req["profile"]
        u=edges[0]["line"][0][0]
        v,h=edges[1]["line"][1]
        pts=[[u,0],[v,0],[v,h],[u,h],[u,0]]
        check(edges==[dict(line=pts[i:i+2]) for i in range(4)])
        check(0<u<v and 0<tau*req["rise"]<h)
        return "Short pitch","kernel: invalid input: a screw sweep's coils meet: its pitch is too short for its profile"
    p=req["a"]
    check(p["kind"]=="box" and p["frame"]==WORLD and min(p["size"])>0)
    w,d,h=p["size"]
    values=req["values"]
    if req["action"]=="chamfer_two":
        check(req["points"]==[[w,d,h/2],[w,d/2,h/2]])
        x,y=values
        check(x>d and 0<y<w)
        return "Two contacts","expected positive length"
    check(req["action"]=="chamfer_distances" and len(values)==3 and min(values)>0)
    check(req["points"]==[[w/2,d,h],[w,d/2,h],[w,d,h/2]])
    widths=[min(d,h),min(w,h),min(w,d)]
    check(sum(a>b for a,b in zip(values,widths))==1)
    check(all(v>gap or v<min(w,d,h)/2 for v,gap in zip(values,widths)))
    return "Three edges","kernel: invalid input: a blend that takes a whole face"


def render(req,stock):
    from worker import num
    from translate import vec
    if req.get("kind")=="screw":
        u=req["profile"][0][0]["line"][0][0]
        v,h=req["profile"][0][1]["line"][1]
        return f'''partdown 2
part "Thread" {{
  frame spindle = place(origin:[0,0,0],z:[0,0,1],x:[1,0,0])
  sketch thread on xz(0) {{ section = rect({num(v-u)},{num(h)},center:{vec([(u+v)/2,h/2])}) }}
  body = sweep(thread,along:helix(pitch:{num(tau*req["rise"])},turns:{num(req["angle"]/tau)},about:spindle))
}}
'''
    if req["action"]=="chamfer_two":
        w,d,h=map(num,req["a"]["size"])
        x,y=map(num,req["values"])
        return f'''partdown 2
part "Two contacts" {{
  sketch block on xy(0) {{ core = rect({w} - {y},{d},center:[({w} - {y}) / 2,{d} / 2]) }}
  main = extrude(block,{h})
  sketch foot on xy(0) {{ strip = rect({y},{d} - {x},center:[{w} - {y} / 2,({d} - {x}) / 2]) }}
  flat = extrude(foot,{h})
  sketch slope on xy(0) {{ corner = polygon([[{w} - {y},{d} - {x}],[{w},{d} - {x}],[{w} - {y},{d}]]) }}
  bevel = extrude(slope,{h})
}}
'''
    text=stock(req["a"])[:-2]
    # Bevel half-spaces commute. Test the largest on untouched stock.
    for j,(size,point) in enumerate(sorted(zip(req["values"],req["points"]),reverse=True)):
        text+=f'  edit{j} = chamfer(edges(near: {vec(point)}),{num(size)})\n'
    return text+"}\n"
