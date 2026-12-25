"""Explicit meridian breaks at extrema and thin coaxial clearances."""
from math import acos, cos, sin, sqrt

from families import axial, separated, turns
from families.contacts import append
from families.followup import require
from families.pivot import path
from rounds import sweep
from translate import place
from worker import rules, source


def render(req):
    if req.get("action")=="offset":
        p = req["a"]
        require(p["kind"]=="torus")
        R,r = p["major"],p["minor"]+req["values"][0]
        require(r>R>0)
        h = sqrt(r*r-R*R)
        a = acos(-R/r)/2
        x,y = R+r*cos(a),r*sin(a)
        return sweep(p,path([0,-h],[R+r,0,x,-y],[0,h,x,y]),True)
    op = req.get("op")
    if op=="difference" and req["a"].get("op")=="fillet":
        ball = req["b"]
        require(ball["kind"]=="sphere")
        plane = place(ball["frame"]["origin"],[0,-1,0],[1,0,0])
        r = ball["radius"]
        return append(turns.render(req["a"]),plane,path([0,-r],[0,r,r,0]),
                      "cut({plan},axis:y,at:0)")
    if op=="fillet":
        return turns.render(req)
    if req.get("kind")=="revolve":
        return separated.horn(req,quarters=True)
    if op in ("union","intersection","difference"):
        for i,j in (("a","b"),("b","a")):
            p,q = req[i],req[j]
            if p.get("kind")=="revolve":
                return separated.horn(p,q,op,i=="b",quarters=True)
            if op=="intersection" and p.get("kind")=="extrude" and q.get("kind")=="cylinder":
                # Use the round 27 through-bore guards before revolving
                # the thin rectangular annulus in one meridian.
                axial.intersection(p,q)
                r = p["profile"][1][0]["arc"]["radius"]
                R,h = q["radius"],p["height"]
                return sweep(p,rules.rect(R-r,h,(R+r)/2,h/2),True)
    return source(req)
