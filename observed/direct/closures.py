"""Selected supports after a bore, arc, cap or edge changes topology."""
from math import sqrt

from direct.supports import rect
from edges import inset
from families.extensions import selected
from families.followup import offset_selection, require
from families.models import round_rectangle
from families.pivot import path
from solids import shifted
from translate import num, place
from worker import rules


def render(req, *, full=False):
    p,points = req["a"],req["points"]
    d, = req["values"]
    e = p["profile"][0]
    lines = []

    def move(name,shape,amount=d):
        lines.extend([f"    {name} = {shape}",f"    moved{name} = offset({name},{num(amount)})"])

    if p["kind"]=="extrude":
        h = p["height"]
        if len(p["profile"])==3:
            require(d<0 and selected(p,points)=={(1,0),(2,0)})
            require([s["line"][0] for s in e]==[[0,0],[40,0],[40,30],[0,30]])
            for j,(arc,) in enumerate(p["profile"][1:]):
                a = arc["arc"]
                move(f"Bore{j}",rules.circle(a["radius"],*a["center"]),-d)
            lines.extend(["    plate = "+rect(0,0,40,30),"    holes = movedBore0 + movedBore1",
                          "    profile = plate - holes"])
        else:
            if len(e)==5:
                inset(p,req)
                vs = [s["line"][0] for s in e]
                require(vs==[[0,0],[4,0],[4,2.4],[3.4,3],[0,3]])
                # x+y <= 6.4 + sqrt(2)*d is redundant iff the inset
                # rectangle's maximum sum 7 + 2*d is no larger.
                shape = rect(0,0,4,3) if not full and 7+2*d<=6.4+sqrt(2)*d else path(*vs)
            else:
                offset_selection(p,points,d)
                xs,ys,r = round_rectangle(p)
                require(d==-r)
                shape = rect(xs[0]-r,ys[0]-r,xs[1]+r,ys[1]+r)
            lines.extend(["    outline = "+shape,"    profile = offset(outline,"+num(d)+")"])
            p = shifted(p,[0,0,-d])
            h += 2*d
        f = p["frame"]
        support = place(f["origin"],f["z"],f["x"])
        body = "extrude(plan,"+num(h)+")"
    else:
        require(p["kind"]=="revolve")
        offset_selection(p,points,d)
        f = p["frame"]
        support = place(f["origin"],[-x for x in f["y"]],f["x"])
        body = "revolve(plan,axis:y,at:0)"
        if len(e)==3:
            a = e[0]["arc"]
            top = e[1]["line"][0][1]+(d if len(points)==2 else 0)
            move("Ball",rules.circle(a["radius"],0,0))
            lines.extend(["    half = "+rect(0,-10,10,top),"    profile = movedBall & half"])
        elif len(e)==4 and "arc" in e[2]:
            a = e[2]["arc"]
            r,z = e[0]["line"][1]
            centre = a["center"][1]
            require(z-d<centre-a["radius"]-d and r+d<a["radius"]+d)
            move("Ball",rules.circle(a["radius"],0,centre))
            move("Wall",rect(-20,-20,r,20))
            lines.extend(["    lower = "+rect(0,z-d,15,centre),"    upper = "+rect(0,centre,15,20),
                          "    dome = upper & movedBall","    blank = lower + dome",
                          "    profile = blank & movedWall"])
        elif len(e)==4:
            (u,z),(w,_),(v,h),_ = [s["line"][0] for s in e]
            # The cap disappears. Continue the taper to the bore.
            tip = z+(w-u)*(h-z)/(w-v)
            lines.extend(["    triangle = "+path([u,z],[w,z],[u,tip]),
                          "    profile = offset(triangle,"+num(d)+")"])
        elif len(e)==6:
            r,h = e[2]["line"][0][0],e[4]["line"][0][1]
            move("Drum",rect(-r,0,r,h))
            lines.extend(["    half = "+rect(0,0,r,h),"    profile = movedDrum & half"])
        else:
            require(len(e)==7 and d>=e[3]["arc"]["radius"])
            w,z = e[1]["line"][0]
            h = e[2]["line"][0][1]
            r,t = e[5]["line"][0]
            move("Foot",rect(-20,z-20,w,h+20))
            move("Stem",rect(-20,z-20,r,t+20))
            lines.extend(["    base = "+rect(0,z-d,w+d+1,h+d),
                          "    shaft = "+rect(0,h+d,r+d+1,t+d),
                          "    foot = movedFoot & base","    head = movedStem & shaft",
                          "    profile = foot + head"])
    return "\n".join(['partdown 2','part "Offset supports" {',f'  sketch plan on {support} {{',
                      *lines,'  }','  result = '+body,'}',''])
