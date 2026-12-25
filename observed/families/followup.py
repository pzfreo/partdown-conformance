"""Isolated survey follow-ups. Only geometry and witnesses enter the reductions."""

import os
from math import asin, atan2, cos, dist, hypot, pi, sin, sqrt, tau

from worker import Gap, rules, source, validate, place, append_cut
from translate import num, loop, vec
from solids import dot, local, shifted
from families.models import arc, line
from families.extensions import compact, selected
from families.contacts import append
from combined import translate

EPS = 1e-8


def require(test, message="outside supported section"):
    if not test:
        raise Gap(message)


def radial(p, pt):
    x, y, z = local(p, pt)
    return [hypot(x, y), z]


def at(c, r, angle):
    return [c[0]+r*cos(angle), c[1]+r*sin(angle)]


def outline(p, edges):
    return dict(p, profile=[edges])


def turned(p, f):
    path, = p["profile"]
    q = radial(p, f["points"][0])
    r = f["size"]
    if len(path) == 6 and all("line" in e for e in path):
        w, top = path[4]["line"][0]
        h = path[3]["line"][0][1]
        disc, level = path[2]["line"][0]
        if dist(q, [w, h]) < EPS and level == h:
            gap = disc-w
            require(0 < gap and r < top-h)
            reach = min(gap, r)
            rise = sqrt(reach*(2*r-reach))
            center = [w+r, h+rise]
            ledge = [line([disc,h],[w+r,h])] if gap > r+EPS else []
            return outline(p, path[:2]+ledge+[
                arc(center, r, atan2(-rise, reach-r), -pi),
                line([w, h+rise], [w, top]), *path[4:]])
        require(level == h)
        require(dist(q, [w, top]) < EPS and 0 < top-h <= r < w)
        run = sqrt((top-h)*(2*r-top+h))
        center = [w-run, top-r]
        return outline(p, path[:3] + [arc(center, r, atan2(h-top+r, run), pi/2),
                                      line([w-run, top], [0, top]), path[-1]])
    require(len(path) == 3 and "arc" in path[1])
    if "arc" in path[0]:
        a, b = [e["arc"] for e in path[:2]]
        R, z = a["radius"], a["center"][1]
        require(a["center"] == [0,z] and b["center"] == [0,-z] and b["radius"] == R
                and 0 < abs(z) < R and dist(q, [sqrt(R*R-z*z),0]) < EPS)
        # The two equal spheres meet in the equatorial plane of the blend.
        if f["act"] == "chamfer":
            theta = asin(z/R)+2*asin(r/(2*R))
            edge = line(at(a["center"],R,-theta), at(b["center"],R,theta))
        else:
            require(f["act"] == "fillet")
            offset = R-r if z > 0 else R+r
            require(offset > abs(z))
            theta = asin(z/offset)
            center = [sqrt(offset**2-z*z), 0]
            start = 0 if z > 0 else pi
            edge = arc(center, r, start-theta, start+theta)
        return outline(p,[arc(a["center"],R,-pi/2,-theta), edge,
                          arc(b["center"],R,theta,pi/2), path[-1]])
    a = path[1]["arc"]
    c, big = a["center"], a["radius"]
    require(a["start"] == 0 and a["sweep"] == pi/2 and
            dist(q, [c[0]+big, c[1]]) < EPS and 0 < r < big/2)
    if f["act"] == "fillet":
        # The centre is r above the flat and big-r from the carrier centre.
        t = asin(r/(big-r))
        center = at(c, big-r, t)
        b = [center[0], c[1]]
        blend = arc(center, r, -pi/2, t)
    else:
        require(f["act"] == "chamfer" or (f["act"] == "chamfer_two" and
                (0, 0) in selected(p, f["points"][1:])))
        chord = r if f["act"] == "chamfer" else f["radii"][0]
        t = 2*asin(chord/(2*big))
        b = [c[0]+big-r, c[1]]
        blend = line(b, at(c, big, t))
    return outline(p, [line(path[0]["line"][0], b), blend,
                       arc(c, big, t, pi/2), path[-1]])


def tangent(a, b, c, d, r):
    def normal(p, q):
        length = dist(p, q)
        return [(p[1]-q[1])/length, (q[0]-p[0])/length]
    n, m = normal(a, b), normal(c, d)
    det = rules.orient([0, 0], n, m)
    require(det > 0)
    u, v = dot(a, n)+r, dot(c, m)+r
    center = [(u*m[1]-v*n[1])/det, (v*n[0]-u*m[0])/det]
    first, last = [[x-r*y for x, y in zip(center, t)] for t in (n, m)]
    start = atan2(-n[1], -n[0])
    return first, arc(center, r, start, start+atan2(det, dot(n, m))), last


def faces(p, action, pts, values):
    edges, = p["profile"]
    indices = [next(iter(selected(p, [pt])))[1] for pt in pts]
    if action == "full_round":
        require(indices == [1, 2, 3] and len(edges) == 4)
        top, h = edges[2]["line"][0]
        b = edges[0]["line"][1][0]
        require(edges[0]["line"] == [[-b, 0], [b, 0]] and 0 < top <= b < h
                and edges[2]["line"][1] == [-top, h])
        lean = b-top
        radius = top*(hypot(h,lean)+lean)/h
        center = [0, h-radius]
        theta = atan2(lean,h)
        x,y = at(center,radius,theta)
        return outline(p, [edges[0], line([b, 0], [x,y]),
                           arc(center,radius,theta,pi-theta), line([-x,y], [-b, 0])])
    i, j = sorted(indices)
    if j-i == len(edges)-2:
        edges = edges[j:]+edges[:j]
        i, j = 0, 2
    require(j == i+2)
    a, b = edges[i]["line"]
    c, d = edges[j]["line"]
    start, curve, end = tangent(a, b, c, d, values[0])
    require(dist(a, start) < dist(a, b) and dist(end, d) < dist(c, d))
    return outline(p, edges[:i]+[line(a, start), curve, line(end, d)]+edges[j+1:])


def sector(p, other=None, op=None, reverse=False):
    """Clip a full turn by two radial half planes bounded beyond both operands."""
    f = p["frame"]
    path, = p["profile"]
    a = p["angle"]
    require(0 < a < tau)
    radius = 1 + max(hypot(*e["arc"]["center"])+e["arc"]["radius"]
                     if "arc" in e else max(hypot(*q) for q in e["line"]) for e in path)
    if other:
        radius += dist(f["origin"], other["frame"]["origin"]) + sum(other.get("size", []))
        radius += other.get("height", 0) + other.get("radius", 0)
    R = 2*radius
    x, y = R*cos(a), R*sin(a)
    if a in (pi/2, 3*pi/2):
        x = 0
    if a == pi:
        y = 0
    front = rules.arc([-R, 0], [R, 0], [0, R])
    back = rules.arc([-x, -y], [x, y], [y, -x])
    inside = (front, "&" if a < pi else "+", back)
    if a == pi:
        inside = front
    outside = (rules.rect(3*R, 3*R, 0, 0), "-", inside)
    plane = place(f["origin"], f["z"], f["x"])
    reverse_cut = reverse and op == "difference"
    if reverse_cut:
        from families.pivot import outline
        section = outline(p) if len(path) == 8 and all("arc" in e for e in path[::2]) else loop(path, 0, 0)
    if reverse_cut and a == pi/2 and other["kind"] == "box" and all(
            dist(f[k], other["frame"][k]) < EPS for k in "xyz"):
        # Cut the full turn from the positive quadrant only. The other
        # three quadrants of this aligned box never meet the tool interior.
        left, low, base = local(p, other["frame"]["origin"])
        width, depth, height = other["size"]
        right, high = left+width, low+depth
        require(left < 0 < right and low < 0 < high)
        block = dict(kind="box", frame=shifted(p, [0, 0, base])["frame"],
                     size=[right, high, height])
        support = place(f["origin"], [-v for v in f["y"]], f["x"])
        text = append(source(block), support, section, "cut({plan},axis:y,at:0)")
        region = (rules.rect(-left, depth, left/2, rules.D(str(low+depth/2))), "+",
                  rules.rect(right, -low, right/2, low/2))
        return append(text, place(block["frame"]["origin"], f["z"], f["x"]),
                      region, "extrude({plan},"+num(height)+")")
    if reverse_cut:
        # B minus A = B intersect (outside the full turn or outside the sector).
        block = dict(kind="box", frame=shifted(p, [-R]*3)["frame"], size=[2*R]*3)
        support = place(f["origin"], [-v for v in f["y"]], f["x"])
        text = append(source(block), support, section, "cut({plan},axis:y,at:0)")
        down = shifted(p, [0, 0, -radius])["frame"]
        text = append(text, place(down["origin"], f["z"], f["x"]), outside,
                      "extrude({plan},"+num(2*radius)+")")
    else:
        text = append_cut(compact(dict(p, angle=tau)), plane, outside, R, -radius)
    if other is None:
        return text
    g = other["frame"]
    plane = place(g["origin"], g["z"], g["x"])
    if other["kind"] == "box":
        w, d, h = other["size"]
        region = rules.rect(w, d, w/2, d/2)
    else:
        require(other["kind"] == "cylinder")
        h = other["height"]
        region = rules.circle(other["radius"], 0, 0)
    if op == "union":
        return append(text, plane, region, "extrude({plan},"+num(h)+")")
    if op == "difference" and not reverse:
        return append_cut(text, plane, region, h, -h)
    reach = R*6
    bound = rules.rect(2*reach, 2*reach, 0, 0)
    text = append_cut(text, plane, bound, reach)
    text = append_cut(text, plane, bound, reach, -(h+reach))
    return append_cut(text, plane, (bound, "-", region), h, -h)


def first(req):
    op = req.get("op")
    if req.get("angle", tau) != tau:
        return sector(req)
    if op in ("union", "intersection", "difference"):
        for key, other in (("a", "b"), ("b", "a")):
            if req[key].get("angle", tau) != tau:
                return sector(req[key], req[other], op, key == "b")
    if op == "direct":
        p, act, pts, vals = (req[k] for k in ("a", "action", "points", "values"))
        if act == "chamfer_two":
            return compact(turned(p, dict(act=act, points=pts, size=vals[0], radii=vals[1:])))
        if act in ("fillet_faces", "full_round"):
            return compact(faces(p, act, pts, vals))
    if op in ("fillet", "chamfer") and req["a"].get("kind") == "revolve":
        return compact(turned(req["a"], req["feature"]))
    return compact(req)


def render(req):
    batch = os.environ["PARTDOWN_COVERAGE_TRIAL"]
    if batch=="round106":
        from families.pole import render
        return render(req)
    if batch=="round105":
        from families.capped_turn import render
        return render(req)
    if batch=="round104":
        if os.getenv("PARTDOWN_CAP_CONTACTS","1")=="1" and req.get("op") in ("intersection","fillet"):
            from families.capped_turn import render
            return render(req)
        from families.extended import render
        return render(req)
    if batch=="round103":
        from families.drive import render
        return render(req)
    if batch=="round102":
        from families.placements import render
        return render(req)
    if batch=="round101":
        from families.mitres import render
        return render(req)
    if batch=="round100":
        from families.chord import render
        return render(req)
    if batch=="round99":
        from families.local_roof import render
        return render(req)
    if batch=="round98":
        from families.ridge import render
        return render(req)
    if batch=="round97":
        from families.projected import render
        # Both operations commute. The difference keeps its original order.
        if req.get("op") in ("intersection","union"):
            req = dict(req,a=req["b"],b=req["a"])
        return render(req, True)
    if batch=="round96":
        from families.axes import render
        return render(req)
    if batch in ("round94","round95"):
        from families.projected_edges import render
        return render(req)
    if batch in ("round92","round93"):
        from families.projected import render
        return render(req,extend=batch=="round93")
    if batch=="round91":
        if req.get("kind")=="extrude" or req.get("action")=="chamfer_two":
            from families.drum import render
        else:
            from families.uneven import render
        return render(req)
    if batch=="round90":
        from families.cubic import render
        return render(req)
    if batch=="round89" and os.getenv("PARTDOWN_SPACE_CUTTER")=="1":
        from families.space_cutter import render
        return render(req)
    if batch=="round89":
        if req.get("op")=="read":
            from families.curved_sew import render
        else:
            from families.recheck import render
        return render(req)
    if batch=="round88":
        from families.sewing import render
        return render(req)
    if batch=="formed":
        from families.limits import formed
        return formed(req)
    if batch in ("round84","round85","round86","round87"):
        from families.uneven import render as uneven
        return uneven(req)
    if batch == "round83":
        from families.setback import render as setback
        return setback(req)
    if batch == "round82":
        from families.recheck import render as recheck
        return recheck(req)
    if batch == "round81":
        from families.collars import render as collars
        return collars(req)
    if batch == "round80":
        from families.elliptic_teeth import render as elliptic_teeth
        return elliptic_teeth(req)
    if batch == "round79":
        from families.twisted import render as twisted
        return twisted(req)
    if batch == "round78":
        from families.bowed import render as bowed
        return bowed(req)
    if batch == "round77":
        from families.quadratic import render as quadratic
        return quadratic(req)
    if batch == "round76":
        from families.shoulders import render as shoulders
        return shoulders(req)
    if batch == "round75":
        from families.posed import render as posed
        return posed(req)
    if batch == "round74":
        from families.loft_tools import render as loft_tools
        return loft_tools(req)
    if batch == "round73":
        from families.imported import render as imported
        return imported(req)
    if batch == "round72":
        from families.uprights import render as uprights
        return uprights(req)
    if batch == "round71":
        from families.sunken import render as sunken
        return sunken(req)
    if batch == "round70":
        from families.cavities import render as cavities
        return cavities(req)
    if batch == "round69":
        from families.trimmed import render as trimmed
        return trimmed(req)
    if batch == "round68":
        from families.round_sections import render as round_sections
        return round_sections(req)
    if batch == "round67":
        from families.clipped_circles import render as clipped_circles
        return clipped_circles(req)
    if batch == "round66":
        from families.reflected import render as reflected
        return reflected(req)
    if batch == "round65":
        from families.cap_turns import render as cap_turns
        return cap_turns(req)
    if batch == "round64":
        from families.meridian_cuts import render as meridian_cuts
        return meridian_cuts(req)
    if batch == "round63":
        from families.oval_edges import render as oval_edges
        return oval_edges(req)
    if batch == "round62":
        from families.spheroids import render as spheroids
        return spheroids(req)
    if batch == "round61":
        from families.alternate_frames import render as alternate
        from families.analytic_edges import check
        text = alternate(req)
        check(text)
        return text
    if batch == "round60":
        from families.remaining_edges import render as remaining_edges
        return remaining_edges(req)
    if batch == "round59":
        from families.affine_round import render as affine_round
        return affine_round(req)
    if batch == "round58":
        from families.ruled_edges import render as ruled_edges
        return ruled_edges(req)
    if batch == "round57":
        from families.profile_edges import render as profile_edges
        return profile_edges(req)
    if batch == "round56":
        from families.riding_edges import render as riding_edges
        return riding_edges(req)
    if batch == "round55":
        from families.tangent_edges import render as tangent_edges
        return tangent_edges(req)
    if batch in ("round53", "round54"):
        from families.analytic_edges import render as analytic_edges
        return analytic_edges(req)
    if batch == "round52":
        from families.oval_treatments import render as treatments
        return treatments(req)
    if batch == "round51":
        from families.oval_loops import render as oval_loops
        return oval_loops(req)
    if batch == "round50":
        from families.near_edges import render as near_edges
        return near_edges(req)
    if batch == "round49":
        from families.touching import render as touching
        text = touching(req)
        validate(text)
        return text
    if batch == "round48":
        from families.axis_limits import render as limits
        text = limits(req)
        validate(text)
        return text
    if batch == "round47":
        from families.adjoining import render as adjoining
        return adjoining(req)
    if batch == "round46":
        from families.end_trims import render as end_trims
        return end_trims(req)
    if batch in ("round44","round45"):
        from families.placed_rims import render as placed_rims
        return placed_rims(req)
    if batch in ("round41", "round42", "round43"):
        from families.screws import render as screws
        return screws(req, batch != "round41")
    elif batch == "round40":
        from families.turns import render as turns
        text = turns(req)
    elif batch == "round39":
        from families.quarters import render as quarters
        text = quarters(req)
    elif batch == "round38":
        from families.separated import render as separated
        text = separated(req, banded=True)
    elif batch == "round37":
        from families.creases import render as creases
        text = creases(req)
    elif batch in ("round35","round36"):
        from families.waists import render as waists
        text = waists(req)
    elif batch == "round34":
        from families.crowns import render as crowns
        text = crowns(req)
    elif batch == "round33":
        from families.eaves import render as eaves
        text = eaves(req)
    elif batch == "round32":
        from families.feet import multiple
        text = multiple(req)
    elif batch == "round31":
        from families.feet import render as feet
        text = feet(req)
    elif batch == "round30":
        from families.stars import render as stars
        text = stars(req)
    elif batch == "round29":
        from families.draft import render as draft
        text = draft(req)
    elif batch == "round28":
        from families.separated import render as separated
        text = separated(req)
    elif batch == "round27":
        from families.axial import render as axial
        text = axial(req)
    elif batch == "round26":
        from families.caps import render as caps
        text = caps(req)
    elif batch == "round25":
        from families.knife import render as knife
        text = knife(req)
    elif batch == "round24":
        from families.mitered import render as mitered
        text = mitered(req)
    elif batch == "round23":
        from families.linear import render as linear
        text = linear(req)
    elif batch == "round22":
        from families.meridians import render as meridians
        text = meridians(req)
    elif batch == "round21":
        from families.planar import render as planar
        text = planar(req)
    elif batch in ("round19", "round20"):
        from families.bends import render as bends
        text = bends(req)
    elif batch == "round18":
        from families.envelopes import extensions
        text = extensions(req)
    elif batch == "round17":
        from families.envelopes import render as envelopes
        text = envelopes(req)
    elif batch == "round16":
        from families.chords import rims
        text = rims(req)
    elif batch == "round15":
        from families.chords import render as chords
        text = chords(req)
    elif batch == "round14":
        from families.limits import render as limits
        text = limits(req)
    elif batch == "round13":
        from families.joints import spatial
        text = spatial(req)
    elif batch == "round12":
        from families.joints import render as joints
        text = joints(req)
    elif batch == "round11":
        from families.pivot import ends
        text = ends(req)
    elif batch == "round6":
        from families.pivot import render as pivot
        text = pivot(req)
    elif batch == "round1":
        text = first(req)
    elif batch == "round2":
        text = second(req)
    elif batch == "round3":
        text = third(req)
    elif batch == "round4":
        text = fourth(req)
    elif batch == "round5" and req.get("op") != "read":
        from families.contacts import render as contacts
        text = contacts(req)
    else:
        text = translate(req, source)
    validate(text)
    return text


def puck(p, t):
    edges, = p["profile"]
    require(len(edges) == 6 and all("arc" in edges[i] for i in (1, 3)))
    radius = edges[2]["line"][0][0]
    h = edges[4]["line"][0][1]
    require(0 < t < min(radius, h/2) and all(
        t >= edges[i]["arc"]["radius"] for i in (1, 3)))
    return dict(kind="cylinder", frame=shifted(p, [0, 0, t])["frame"],
                radius=radius-t, height=h-2*t)


def polygon_section(p, vertices):
    return outline(p, [line(a, b) for a, b in zip(vertices, vertices[1:]+vertices[:1])])


def moved_prism(p, pts, matrix):
    """Intersect a rigidly moved side with the two fixed neighbouring planes."""
    path, = p["profile"]
    hits = selected(p, pts)
    if len(path) == 5 and hits == {(0,2), (0,3)}:
        a = path[2]["arc"]
        x, y = a["center"]
        r = a["radius"]
        dy = dot(matrix[3::4], p["frame"]["y"])
        require(dist(matrix[3::4], [dy*v for v in p["frame"]["y"]]) < EPS and y+dy > 0
                and a["start"] == 0 and a["sweep"] == pi/2
                and all(abs(v-int(i//4 == i%4)) < EPS for i,v in enumerate(matrix) if i%4 != 3))
        y += dy
        return outline(p,[path[0],line(path[1]["line"][0],[x+r,y]),arc([x,y],r,0,pi/2),
                          line([x,y+r],[0,y+r]),line([0,y+r],path[0]["line"][0])])
    require(len(path) == 4 and hits == {(0,1)})
    w,h = path[2]["line"][0]
    require(path[0]["line"] == [[0,0],[w,0]] and path[2]["line"][1] == [0,h])
    f = p["frame"]
    rows = [matrix[i:i+4] for i in range(0,12,4)]
    normal = [dot(row[:3], f["x"]) for row in rows]
    point = shifted(p,[w,0,0])["frame"]["origin"]
    moved = [dot(row[:3], point)+row[3] for row in rows]
    nx,ny,nz = [dot(normal, f[k]) for k in "xyz"]
    rhs = dot(normal, moved)-dot(normal, f["origin"])
    require(abs(nz) < EPS and nx > 0 and min(rhs, rhs-ny*h) > 0)
    return polygon_section(p, [[0,0],[rhs/nx,0],[(rhs-ny*h)/nx,h],[0,h]])


def offset_selection(p, pts, d):
    edges, = p["profile"]
    if p["kind"] == "extrude":
        if len(edges) == 8 and len(pts) == 10:
            from families.models import round_rectangle
            xs,ys,r = round_rectangle(p)
            ends = [local(p,q)[2] for q in pts]
            require(all(any(abs(z-end)<EPS for z in ends) for end in (0,p["height"])))
            sides = [q for q,z in zip(pts,ends) if EPS < z < p["height"]-EPS]
            require(len(selected(p,sides)) == 8 and r == -d and p["height"] > 2*r)
            return dict(kind="box",frame=shifted(p,[xs[0],ys[0],r])["frame"],
                        size=[xs[1]-xs[0],ys[1]-ys[0],p["height"]-2*r])
        require(len(edges) == 6 and selected(p,pts) == {(0,4)})
        w,h = edges[2]["line"][0]
        require(abs(edges[4]["line"][0][1]+d-h) < EPS)
        return dict(kind="box", frame=p["frame"], size=[w,h,p["height"]])
    require(p["kind"] == "revolve")
    hits = selected(p,pts)
    if len(edges) == 3 and "arc" in edges[0]:
        a = edges[0]["arc"]
        require(a["center"] == [0,0] and a["start"] == -pi/2 and (0,0) in hits)
        r = a["radius"]+d
        z = edges[1]["line"][0][1]+(d if (0,1) in hits else 0)
        require(r > 0 and z > -r)
        if z >= r:
            return dict(kind="sphere",frame=p["frame"],radius=r)
        angle = asin(z/r)
        return outline(p,[arc([0,0],r,-pi/2,angle),line(at([0,0],r,angle),[0,z]),
                          line([0,z],[0,-r])])
    if len(edges) == 4 and "arc" in edges[2]:
        require(len(hits) == 3)
        a = edges[2]["arc"]
        r = a["radius"]+d
        x,z = edges[0]["line"][1]
        x,z = x+d,z-d
        require(0 < x < r and a["center"][0] == 0 and a["start"] > 0)
        angle = atan2(sqrt(r*r-x*x),x)
        return outline(p,[line([0,z],[x,z]),line([x,z],at(a["center"],r,angle)),
                          arc(a["center"],r,angle,pi/2),line([0,a["center"][1]+r],[0,z])])
    if len(edges) == 4 and len(hits) == 4:
        (u,z),(w,_),(v,h),_ = [e["line"][0] for e in edges]
        slope = (w-v)/(h-z)
        require(slope > 0)
        # Offset the sloping support by its normal distance. The end cap vanishes.
        outer = w+d*hypot(1,slope)
        tip = z+(outer-u+d)/slope
        require(z-d < tip <= h+d and u > d)
        return polygon_section(p, [[u-d,z-d],[outer+d*slope,z-d],[u-d,tip]])
    if len(edges) == 7 and len(hits) == 6:
        require(edges[3]["arc"]["sweep"] == -pi/2 and d >= edges[3]["arc"]["radius"])
        w,z = edges[1]["line"][0]
        h = edges[2]["line"][0][1]
        u,v = edges[5]["line"][0]
        return polygon_section(p,[[0,z-d],[w+d,z-d],[w+d,h+d],[u+d,h+d],[u+d,v+d],[0,v+d]])
    require(hits == {(0,j) for j in range(5)})
    return puck(p,-d)


def move(req):
    from solids import box_faces, resize
    p, pts, values = req["a"], req["points"], req["values"]
    if req["action"] == "offset_faces":
        return offset_selection(p, pts, values[0])
    if p["kind"] == "extrude":
        return moved_prism(p, pts, values)
    require(max(abs(v - int(i//4 == i%4)) for i, v in enumerate(values)
                if i%4 != 3) < 1e-14, "rotation beyond frame roundoff")
    delta = values[3::4]
    if p["kind"] == "box":
        return resize(p, {(i, j): (2*j-1)*dot(p["frame"]["xyz"[i]], delta)
                          for i, j in box_faces(p, pts)})
    if p["kind"] == "revolve" and len(pts) == 1:
        edges, = p["profile"]
        require(len(edges) in (2, 3) and "arc" in edges[0] and "line" in edges[-1])
        carrier = edges[0]["arc"]
        c, r = carrier["center"], carrier["radius"]
        lo, hi = edges[-1]["line"]
        rho, z = radial(p, pts[0])
        require(abs(lo[1]-z) < EPS and abs(hi[1]-z) < EPS and lo[0] < rho < hi[0])
        level = z + dot(p["frame"]["z"], delta)
        require(abs(level-c[1]) < r)
        theta = asin((level-c[1])/r)
        right = at(c, r, theta)
        if c[0] > r:
            left = at(c, r, pi-theta)
            return outline(p, [arc(c, r, theta, pi-theta), line(left, right)])
        require(c[0] == 0)
        return outline(p, [arc(c, r, theta, pi/2), line([0, c[1]+r], [0, level]),
                           line([0, level], right)])
    require(p["kind"] == "cone" and len(pts) == 1)
    rho, z = radial(p, pts[0])
    require(abs(z) < EPS and rho < p["bottom"])
    dz = dot(p["frame"]["z"], delta)
    radius = p["bottom"] + dz*(p["top"]-p["bottom"])/p["height"]
    require(radius > 0 and dz < p["height"])
    return dict(shifted(p, [0, 0, dz]), bottom=radius, height=p["height"]-dz)


def thicken(p, pts, t):
    from solids import box_faces
    require(t != 0)
    if len(pts) == 2 and p["kind"] == "extrude":
        require(selected(p, pts) == {(0, 2), (0, 3)})
        path, = p["profile"]
        require(len(path) == 6)
        (w, d), (u, _), (_, v) = [e["line"][0] for e in path[2:5]]
        require(path[2]["line"][1] == [u, d] and path[3]["line"][1] == [u, v]
                and 0 < abs(t) < min(w-u, v-d, u, d))
        # Two meeting slabs, mitred at the intersection of the offset lines.
        low, high = sorted((0, t))
        vs = [[u+low,d+low],[w,d+low],[w,d+high],[u+high,d+high],[u+high,v],[u+low,v]]
        return outline(p, [line(a,b) for a,b in zip(vs, vs[1:]+vs[:1])])
    require(len(pts) == 1)
    if p["kind"] == "box":
        (i, side), = box_faces(p, pts)
        size = p["size"].copy()
        origin = [0]*3
        origin[i] = side*size[i]+min(0, (2*side-1)*t)
        size[i] = abs(t)
        return dict(shifted(p, origin), size=size)
    if p["kind"] == "sphere":
        low, high = sorted((p["radius"], p["radius"]+t))
        require(low > 0 and abs(dist(pts[0], p["frame"]["origin"])-p["radius"]) < EPS)
        return dict(op="difference", a=dict(p, radius=high), b=dict(p, radius=low))
    rho, z = radial(p, pts[0])
    if p["kind"] == "torus":
        r, R = p["minor"], p["major"]
        require(abs(hypot(rho-R, z)-r) < EPS and 0 < r+t < R)
        outer, inner = sorted((r, r+t), reverse=True)
        return dict(op="difference", a=dict(p, minor=outer), b=dict(p, minor=inner))
    if p["kind"] == "extrude":
        if abs(z-p["height"]) < EPS:
            return dict(shifted(p, [0, 0, p["height"]+min(0,t)]), height=abs(t))
        require(selected(p, pts) == {(1, 0)})
        a = p["profile"][1][0]["arc"]
        require(abs(a["sweep"]) == tau)
        p = dict(kind="cylinder", frame=shifted(p, [*a["center"], 0])["frame"],
                 radius=a["radius"], height=p["height"])
        t = -t
    else:
        require(p["kind"] == "cylinder" and abs(rho-p["radius"]) < EPS and 0 < z < p["height"])
    lo, hi = sorted((p["radius"], p["radius"]+t))
    require(lo > 0)
    return dict(kind="extrude", frame=p["frame"], height=p["height"],
                profile=[[arc([0, 0], hi, 0, tau)], [arc([0, 0], lo, 0, -tau)]])


def shell(p, pts, t):
    f = p["frame"]
    if p["kind"] == "box":
        from solids import hollow
        return add_tool(source(p), hollow(p, pts, t), True)
    if p["kind"] == "revolve" and not pts:
        edges, = p["profile"]
        require(len(edges) == 6 and all("arc" in edges[i] for i in (1, 3)))
        a, b = [edges[i]["arc"] for i in (1, 3)]
        if 0 < t < min(a["radius"], b["radius"]):
            x, low = a["center"]
            y, high = b["center"]
            r, s = a["radius"]-t, b["radius"]-t
            require(abs(x+r-y-s) < EPS and high > low)
            region = loop([line([0,low-r],[x,low-r]), arc(a["center"],r,-pi/2,0),
                           line([x+r,low],[y+s,high]), arc(b["center"],s,0,pi/2),
                           line([y,high+s],[0,high+s])])
            return append(compact(p), place(f["origin"], [-v for v in f["y"]], f["x"]),
                          region, "cut({plan},axis:y,at:0)")
        tool = puck(p, t)
        support = place(f["origin"], f["z"], f["x"])
        return append_cut(compact(p), support, rules.circle(tool["radius"], 0, 0),
                          tool["height"], -t-tool["height"])
    require(p["kind"] == "extrude" and len(pts) == 1)
    path, *holes = p["profile"]
    h = p["height"]
    require(0 < 2*t < h)
    support = place(f["origin"], f["z"], f["x"])
    if holes:
        require(len(holes) == 1 and len(path) == 4 and abs(local(p, pts[0])[2]-h) < EPS)
        w, d = path[2]["line"][0]
        bore = holes[0][0]["arc"]
        require(abs(bore["sweep"]) == tau and len(holes[0]) == 1)
        region = (rules.rect(w-2*t,d-2*t,w/2,d/2), "-",
                  rules.circle(bore["radius"]+t, *bore["center"]))
        return append_cut(compact(p), support, region, h-t, -h)
    if all("line" in e for e in path):
        require(len(path) == 6 and selected(p, pts) == {(0, 2)})
        w, d = path[2]["line"][0]
        u, v = path[4]["line"][0]
        require(2*t < min(u, d, w-u, v-d))
        c = path[3]["line"][0][0]
        if c != u:
            slope = (u-c)/(v-d)
            low = c-t*hypot(1, slope)
            top = low+slope*(v-d-t)
            require(min(low, top) > t and max(low, top) < w-t)
            vs = [[t,t], [w-t,t], [w-t,d], [low,d], [top,v-t], [t,v-t]]
            region = rules.outline([(rules.D(str(x)),rules.D(str(y))) for x,y in vs])
            return append_cut(compact(p), support, region, h-2*t, t-h)
        region = (rules.rect(w-2*t, d-t, w/2, (d+t)/2), "+",
                  rules.rect(u-2*t, v-2*t, u/2, v/2))
        return append_cut(compact(p), support, region, h-2*t, t-h)
    require(abs(local(p, pts[0])[2]-h) < EPS and len(path) == 12)
    curves = []
    for e in path[::2]:
        a = e["arc"]
        r = a["radius"] + (t if a["sweep"] < 0 else -t)
        require(r > 0)
        curves.append(dict(a, radius=r))
    inner = []
    for a, b in zip(curves, curves[1:]+curves[:1]):
        inner.extend([dict(arc=a), line(at(a["center"], a["radius"], a["start"]+a["sweep"]),
                                        at(b["center"], b["radius"], b["start"]))])
    return append_cut(compact(p), support, loop(inner[:-1], 0, 0), h-t, -h)


def second(req):
    if req.get("op") == "shell":
        f = req["feature"]
        return shell(req["a"], f["points"], f["size"])
    if req.get("op") == "direct":
        if req["action"] == "thicken":
            return compact(thicken(req["a"], req["points"], req["values"][0]))
        if req["action"] in ("move_faces", "offset_faces"):
            return compact(move(req))
    return compact(req)


def grow(p, t):
    require(t > 0)
    path, = p["profile"]
    if p["kind"] == "extrude":
        from edges import roll
        require(len(path) == 3 and all("line" in e for e in path))
        core = [e["line"][0] for e in path]
        require(rules.orient(*core) > 0)
        h = p["height"]+2*t
        section = [arc([0, t], t, -pi/2, 0), line([t, t], [t, h-t]),
                   arc([0, h-t], t, 0, pi/2), line([0, h], [0, 0])]
        return roll(dict(shifted(p, [0, 0, -t]), height=h), core, section)
    require(len(path) == 7 and "arc" in path[3])
    r, h = path[2]["line"][0]
    b, z = path[5]["line"][0]
    inner = path[3]["arc"]
    center, s = inner["center"], inner["radius"]
    require(0 < t < s and abs(center[0]-b-s) < EPS and abs(center[1]-h-s) < EPS)
    return outline(p, [
        line([0, -t], [r, -t]), arc([r, 0], t, -pi/2, 0),
        line([r+t, 0], [r+t, h]), arc([r, h], t, 0, pi/2),
        line([r, h+t], [center[0], h+t]), arc(center, s-t, -pi/2, -pi),
        line([b+t, center[1]], [b+t, z]), arc([b, z], t, 0, pi/2),
        line([b, z+t], [0, z+t]), line([0, z+t], [0, -t])])


def vertical(p, points, radii):
    path, = p["profile"]
    vs = [e["line"][0] for e in path]
    corners = {}
    for pt, r in zip(points, radii, strict=True):
        x, y, z = local(p, pt)
        hits = [i for i, q in enumerate(vs) if dist([x, y], q) < EPS]
        require(0 < z < p["height"] and len(hits) == 1 and hits[0] not in corners)
        i = hits[0]
        corners[i] = tangent(vs[i-1], vs[i], vs[i], vs[(i+1) % len(vs)], r)
    result = []
    for i, q in enumerate(vs):
        a = corners[(i-1) % len(vs)][2] if (i-1) % len(vs) in corners else vs[i-1]
        b = corners[i][0] if i in corners else q
        require(dot([x-y for x, y in zip(b, a)], [x-y for x, y in zip(q, vs[i-1])]) > 0,
                "setbacks meet on the short side")
        result.append(line(a, b))
        if i in corners:
            result.append(corners[i][1])
    return outline(p, result)


def third(req):
    if req.get("op") == "fillet" and req["a"].get("kind") == "box":
        # Two interior points of the same edge describe a single cut.
        from families.contacts import section
        from families.pivot import path
        p, f = req["a"], req["feature"]
        w, d, h = p["size"]
        r = f["size"]
        require(len(f["points"]) == 2 and 0 < r < min(d,h))
        for pt in f["points"]:
            x, y, z = local(p, pt)
            require(0 < x < w and abs(y)+abs(z-h) < EPS)
        k = r-r/sqrt(2)
        return section(source(p), p, [0,0,h], (1,2), (1,-1), w,
                       path([0,0], [r,0], [0,r,k,k]))
    if req.get("kind") == "slab":
        raise Gap("varying slope across edge needs a saddle surface")
    if req.get("op") != "direct":
        return compact(req)
    p, act, pts, vals = (req[k] for k in ("a", "action", "points", "values"))
    if act == "offset":
        if p["kind"] == "torus":
            major, radius = p["major"], p["minor"]+vals[0]
            require(radius > major)
            # The two axis contacts are exactly radial zero by construction.
            top = sqrt(radius**2-major**2)
            # Split at the outer equator. Each subarc is shorter than pi.
            region = (f"path({vec([0, -top])},arc({vec([major+radius, 0])},"
                      f"through:{vec([major, -radius])}),arc({vec([0, top])},"
                      f"through:{vec([major, radius])}))")
            f = p["frame"]
            support = place(f["origin"], [-v for v in f["y"]], f["x"])
            return append('partdown 2\npart "Benchmark" {\n}\n', support, region,
                          "revolve({plan},axis:y,at:0)")
        return compact(grow(p, vals[0]))
    if act == "fillet_radii":
        return compact(vertical(p, pts, vals))
    if act == "fillet_g2":
        raise Gap("no verified G2 transition on a curved support")
    if act == "chamfer_two":
        require(p.get("kind") == "revolve", "skew supports need varying contact curves")
        path, = p["profile"]
        require(len(path) == 2 and selected(p, pts[1:]) == {(0, 1)})
        a = path[0]["arc"]
        start, end = path[1]["line"]
        require(dist(radial(p, pts[0]), start) < EPS and a["center"] == [0, 0])
        theta = a["start"]+a["sweep"]-2*asin(vals[1]/(2*a["radius"]))
        q = [start[0], start[1]-vals[0]]
        return compact(outline(p, [arc(a["center"], a["radius"], a["start"], theta),
                                   line(at(a["center"], a["radius"], theta), q), line(q, end)]))
    raise Gap("unresolved blend")


def meetings(p, prior, later):
    path, = p["profile"]
    vs = [e["line"][0] for e in path]
    w = vs[1][0]
    radii = {}
    for f in (prior, later):
        require(len(f["points"]) == 1)
        x, y, z = local(p, f["points"][0])
        require(0 < z < p["height"])
        hits = [i for i, v in enumerate(vs) if dist(v, [x, y]) < EPS]
        require(len(hits) == 1 and hits[0] not in radii)
        radii[hits[0]] = f["size"]
    if len(path) == 4 and set(radii) == {0, 1}:
        # Two convex removals trim each other at the crossing of the arcs.
        left, right = radii[0], radii[1]
        a, b = [left, left], [w-right, right]
        length = dist(a, b)
        require(length > 0 and max(left, right) < w <= left+right)
        along = (left*left - right*right + length*length)/(2*length)
        across = sqrt(max(0, left*left - along*along))
        u, v = [(q-t)/length for q, t in zip(b, a)]
        candidates = [[a[0]+along*u-sign*across*v, a[1]+along*v+sign*across*u]
                      for sign in (-1, 1)]
        hits = [q for q in candidates if b[0]-EPS <= q[0] <= a[0]+EPS
                and -EPS <= q[1] <= min(left, right)+EPS]
        require(len(hits) == 1)
        x, y = hits[0]
        return outline(p, [arc(a, left, pi, atan2(y-left, x-left) % tau),
                           arc(b, right, atan2(y-right, x-b[0]), 0),
                           line([w, right], vs[2]), path[2], line(vs[3], [0, left])])
    require(len(path) == 6 and set(radii) == {2, 3})
    u, h = vs[3]
    outer, inner = radii[2], radii[3]
    gap = w-u
    combined = outer+inner
    require(gap <= combined+EPS)
    # Opposite curvatures are externally tangent. Keep the first centre fixed.
    rise = sqrt(combined**2-(gap-combined)**2)
    low, high = h-outer, h+inner
    if next(iter(radii)) == 2:
        high = low+rise
    else:
        low = high-rise
    require(0 < low and high < vs[4][1])
    theta = atan2(rise, combined-gap)
    return outline(p, [path[0], line(vs[1], [w, low]), arc([w-outer, low], outer, 0, theta),
                       arc([u+inner, high], inner, theta-pi, -pi),
                       line([u, high], vs[4]), path[4], path[5]])


def shaft(p, feature):
    edges, = p["profile"]
    require(len(edges) == 10 and len(feature["points"]) == 2)
    bottom = edges[0]["line"][1][0]
    top, h = edges[-2]["line"][0]
    r = feature["size"]
    require(all(any(dist(radial(p, pt), q) < EPS for pt in feature["points"])
                for q in ([bottom, 0], [top, h])) and 0 < r < min(bottom, top))
    return outline(p, [line([0, 0], [bottom-r, 0]), line([bottom-r, 0], [bottom, r]),
                       line([bottom, r], edges[1]["line"][1]), *edges[2:-3],
                       line(edges[-3]["line"][0], [top, h-r]), line([top, h-r], [top-r, h]),
                       line([top-r, h], [0, h]), edges[-1]])


def plate(p, f):
    from families.models import all_edges
    from families.contacts import section
    # The existing inset validator also checks all twelve distinct selections.
    all_edges(p, f)
    path, = p["profile"]
    w, d = path[2]["line"][0]
    r, h = f["size"], p["height"]
    require([e["line"][0] for e in path] == [[0, 0], [w, 0], [w, d], [0, d]])
    require(0 < 2*r < min(h, d, w))
    box = dict(kind="box", frame=shifted(p, [r, r, 0])["frame"], size=[w-2*r, d-2*r, h])
    text = source(box)
    # Both poles lie exactly on the axis. Preserve the short cylindrical band.
    k = r/sqrt(2)
    meridian = (f"path([0,0],arc({vec([r, r])},through:{vec([k, r-k])}),"
                f"line({vec([r, h-r])}),arc({vec([0, h])},through:{vec([k, h-r+k])}))")
    for x, sx in [(r, -1), (w-r, 1)]:
        text = section(text, p, [x, r, 0], (0, 2), (sx, 1), d-2*r, meridian, True)
    for y, sy in [(r, -1), (d-r, 1)]:
        text = section(text, p, [r, y, 0], (1, 2), (sy, 1), w-2*r, meridian, True)
    for x in (r, w-r):
        for y in (r, d-r):
            frame = shifted(p, [x, y, 0])["frame"]
            # Use the adjacent straight strip's meridian axes for each cap.
            sign = -1 if y == r else 1
            axis = [sign*q for q in frame["y"]]
            normal = rules.cross(axis, frame["z"])
            text = append(text, place(frame["origin"], normal, axis),
                          meridian, "revolve({plan},axis:y,at:0)")
    return text


def add_tool(text, tool, cut):
    if tool.get("op") == "union":
        return add_tool(add_tool(text, tool["a"], cut), tool["b"], cut)
    if tool.get("op") == "many" and tool["a"] is None:
        for q in tool["tools"]:
            text = add_tool(text, q, cut)
        return text
    f = tool["frame"]
    support = place(f["origin"], f["z"], f["x"])
    if tool["kind"] == "box":
        w, d, h = tool["size"]
        shape = rules.rect(w, d, w/2, d/2)
    elif tool["kind"] == "cylinder":
        h = tool["height"]
        shape = rules.circle(tool["radius"], 0, 0)
    elif tool["kind"] == "revolve":
        require(tool["angle"] == tau)
        path, = tool["profile"]
        require(len(path) == 4 and all("line" in e for e in path))
        (a,b),(x,y),(c,d),(u,v) = [e["line"][0] for e in path]
        require(a == u and x == c and b == y and d == v and 0 < a < c and b < d)
        support = place(f["origin"], [-q for q in f["y"]], f["x"])
        return append(text, support, rules.rect(c-a,d-b,(a+c)/2,(b+d)/2),
                      ("cut" if cut else "revolve")+"({plan},axis:y,at:0)")
    elif tool["kind"] == "extrude":
        path, = tool["profile"]
        if all("line" in e for e in path):
            shape = rules.outline([tuple(rules.D(str(x)) for x in e["line"][0]) for e in path])
            if cut:
                return append_cut(text,support,shape,tool["height"],-tool["height"])
            return append(text,support,shape,"extrude({plan},"+num(tool["height"])+")")
        h = tool["height"]
        require(any("arc" in e for e in path))
        i = next(i for i, e in enumerate(path) if "line" in e)
        shape = loop(path[i+1:]+path[:i], 0, 0)
    else:
        raise Gap("no evidenced construction for "+tool["kind"])
    if cut:
        return append_cut(text, support, shape, h, -h)
    return append(text, support, shape, "extrude({plan},"+num(h)+")")


def fourth(req):
    from families.models import hollow_round
    from families.contacts import section, corner
    op = req.get("op")
    if req.get("kind") == "screw":
        raise Gap("no verified screw motion with axial rise")
    if op in ("union", "difference"):
        return add_tool(fourth(req["a"]), req["b"], op == "difference")
    if op == "many" and req.get("a") is not None:
        text = fourth(req["a"])
        for q in req["tools"]:
            text = add_tool(text, q, True)
        return text
    if op == "shell":
        reduced = hollow_round(req["a"], req["feature"])
        return add_tool(compact(reduced["a"]), reduced["b"], True)
    if op == "chamfer" and req["a"].get("kind") == "revolve":
        return compact(shaft(req["a"], req["feature"]))
    if op == "fillet":
        p, f = req["a"], req["feature"]
        if p.get("op") == "fillet":
            return compact(meetings(p["a"], p["feature"], f))
        if p.get("op") == "union":
            a, b = p["a"], p["b"]
            if a.get("kind") == "box" and b.get("kind") == "extrude":
                path, = b["profile"]
                start, end = path[0]["line"]
                x,y,z = local(b,f["points"][0])
                require(len(f["points"]) == 1 and dist([x,y],start) < EPS and
                        0 < z < b["height"] and end[1] == start[1] and end[0] > x+f["size"])
                return section(fourth(p), b, [*start,0], (0,1), (1,-1),
                               b["height"], corner(f["size"]), True)
            if a.get("op") == "union" and b.get("kind") == "revolve":
                tube, bottom = a["a"], a["b"]
                require(all(q.get("kind") == "revolve" and q["frame"] == b["frame"]
                            and q["angle"] == tau for q in (tube,bottom,b)))
                def bounds(q):
                    edges, = q["profile"]
                    (u,z),(w,t),(v,h),(x,y) = [e["line"][0] for e in edges]
                    require(u == x and w == v and z == t and h == y and u < w and z < h)
                    return u,w,z,h
                u,w,z,h = bounds(tube)
                lo,R,start,low = bounds(bottom)
                hi,S,high,end = bounds(b)
                r = f["size"]
                require(u == lo == hi and z == low and h == high and w+r < min(R,S)
                        and 2*r < h-z and len(f["points"]) == 2 and
                        all(any(dist(radial(tube,q),[w,t]) < EPS for q in f["points"]) for t in (z,h)))
                return compact(outline(tube, [
                    line([u,start],[R,start]),line([R,start],[R,z]),line([R,z],[w+r,z]),
                    arc([w+r,z+r],r,-pi/2,-pi),line([w,z+r],[w,h-r]),
                    arc([w+r,h-r],r,pi,pi/2),line([w+r,h],[S,h]),line([S,h],[S,end]),
                    line([S,end],[u,end]),line([u,end],[u,start])]))
            require(a.get("kind") == b.get("kind") == "box" and len(f["points"]) == 1)
            w, d, h = a["size"]
            x, y, z = local(a, f["points"][0])
            require(dist(local(a, b["frame"]["origin"]), [0, 0, h]) < EPS and
                    abs(x-b["size"][0]) < EPS and abs(z-h) < EPS and
                    0 < y < d and d == b["size"][1] and x+f["size"] < w)
            return section(fourth(p), a, [x, 0, h], (0, 2), (1, 1), d, corner(f["size"]), True)
        if p.get("kind") == "extrude" and len(f["points"]) == 2:
            edges, *holes = p["profile"]
            require(len(edges) == 8 and "arc" in edges[4])
            x, y = edges[3]["line"][0]
            r = f["size"]
            points = [local(p,pt) for pt in f["points"]]
            require(edges[6]["line"][0] == [-x,y] and 0 < r < edges[3]["line"][1][1]-y
                    and x+r < edges[2]["line"][0][0] and all(
                        any(dist(q[:2], [side*x,y]) < EPS and 0 < q[2] < p["height"]
                            for q in points) for side in (-1,1)))
            path = [*edges[:2], line(edges[2]["line"][0],[x+r,y]),
                    arc([x+r,y+r],r,-pi/2,-pi), line([x,y+r],edges[3]["line"][1]),
                    edges[4], line(edges[5]["line"][0],[-x,y+r]),
                    arc([-x-r,y+r],r,0,-pi/2), line([-x-r,y],edges[6]["line"][1]), edges[7]]
            return compact(dict(p, profile=[path,*holes]))
        if p.get("kind") == "extrude" and len(f["points"]) == 12:
            return plate(p, f)
    if req.get("kind") in ("revolve", "extrude"):
        return compact(req)
    return translate(req, source)
