"""Three unequal rounds with a common spherical corner and two tangent transitions."""
import os
from math import sqrt

from families.followup import add_tool, require
from families.contacts import append
from families.imported import filename
from families.pivot import path
from solids import local, shifted
from translate import num, place, vec
from worker import Program, rules, source


def cutter(length,r,big,limit=None):
    # Inward radial coordinates, axial distance from the far end unless limit is set.
    a,b = length-2.5*big,length-1.5*big
    fixed_slope = os.getenv("PARTDOWN_COVERAGE_TRIAL")=="round85"
    if fixed_slope:
        a,b = length-3*big+r,length-big-r
    long_join = os.getenv("PARTDOWN_COVERAGE_TRIAL")=="round86"
    if long_join:
        require(big/3<=r<big)
        a,b = length-2.75*big,length-1.25*big
    scaled = os.getenv("PARTDOWN_COVERAGE_TRIAL")=="round87"
    if scaled:
        span = sqrt(big*(big-r))
        a,b = length-2*big-span/2,length-2*big+span/2
    unit = os.getenv("PARTDOWN_COVERAGE_TRIAL")=="round91"
    if unit:
        a,b = length-2*big-(big-r)/2,length-2*big+(big-r)/2
    lo,hi = -1.5*big,length-big/2
    start,depth = -big,length
    if limit is not None:
        # Measure inward from the corner. Keep the first 2r clear of
        # the growth region so the whole joining sphere fits.
        require(0<r<big<=limit and length>3*limit)
        a,b = r+1.25*limit,2.75*limit
        if os.getenv("PARTDOWN_SMALL_CORNER")=="small-unit":
            unit=True
            centre=r+1.5*limit
            a,b=centre-(big-r)/2,centre+(big-r)/2
            require(2*r<a<b<3*limit)
        lo,hi = 0,length+1.5*limit
        start,depth = r,length+limit-r
    lines = ['partdown 2','part "Transition cutter" {',
             '  sketch blank on xy('+num(start)+') { base = '+rules.rect(5*big,5*big,big/2,big/2)+' }',
             '  stock = extrude(blank,'+num(depth)+')']
    for j,(z,t) in enumerate(((lo,r),(a,r),(b,big),(hi,big))):
        lines.append('  sketch ring'+str(j)+' on xy('+num(z)+') { disk'+str(j)+' = '+rules.circle(t,t,t)+' }')
    lines.append('  bore = cut(loft: [ring0,ring1,ring2,ring3])')
    rho = min(big/2,3*r/4) if os.getenv("PARTDOWN_WIDE_JOIN")=="1" else big/8
    if fixed_slope:
        rho = min(r,2*(big-r))/4
    if long_join:
        rho = big/4
    for j,(z,t) in enumerate(((a,r),(b,big))):
        if scaled:
            rho = t/2
        if unit:
            rho = min(r,big-r)/2
        elif limit is not None:
            rho = min(t/2,limit/4)
        witness = vec([.4*t,.2*t,z])
        lines.append(f'  blend{j} = fillet(edges(near: {witness}),{num(rho)})')
    # Keep only the southwest quadrant of the cavity at each height.
    boundary = path([r,lo],[r,a],[big,b],[big,hi],[4*big,hi],[4*big,lo])
    for j,axis in enumerate(('xz','yz')):
        lines.extend([f'  sketch limit{j} on {axis}(0) {{ outline{j} = {boundary} }}',
                      f'  trim{j} = cut(limit{j})'])
    return '\n'.join(lines+['}',''])


def render(req):
    if req.get("op")=="difference":
        body = render(req["a"])
        return Program(add_tool(body,req["b"],True),body.tool,*body.additional.values())
    if req.get("op")!="direct":
        return source(req)
    p = req["a"]
    require(req["action"]=="fillet_radii" and p["kind"]=="box")
    w,f = p["size"],p["frame"]
    radii,points = {},{}
    for pt,r in zip(req["points"],req["values"],strict=True):
        q = local(p,pt)
        i, = [j for j,h in enumerate(w) if abs(q[j]-h)>1e-8]
        require(0<q[i]<w[i] and r>0)
        radii[i],points[i] = r,pt
    require(len(radii)==3 and len(set(radii.values()))==3)
    mode = os.getenv("PARTDOWN_SMALL_CORNER","0")
    require(mode in ("0","1","middle","small-unit"))
    k = sorted(radii,key=radii.get)[{"0":2,"1":0,"middle":1,"small-unit":0}[mode]]
    joint = radii[k]
    require(3*max(radii.values())<min(w))
    text = source(p)[:-2]+f'  mainRound = fillet(edges(near: {vec(points[k])}),{num(joint)})\n}}\n'
    centre = [x-joint for x in w]
    o = shifted(p,centre)["frame"]["origin"]
    text = append(text,place(o,[-t for t in f["z"]],f["x"]),
                  rules.rect(2*joint,2*joint,joint,-joint),"cut({plan},depth:"+num(2*joint)+")")
    tools = []
    for i in sorted(set(radii)-{k}):
        inward = radii[i]>joint
        if inward:
            tool = cutter(w[i],joint,radii[i],max(radii.values()))
        else:
            tool = cutter(w[i],radii[i],joint)
        tools.append(tool)
        origin = w.copy()
        if not inward:
            origin[i] = 0
        z = f["xyz"[i]]
        if inward:
            z = [-t for t in z]
        x = [-t for t in f["xyz"[(i+(2 if inward else 1))%3]]]
        frame = dict(origin=shifted(p,origin)["frame"]["origin"],x=x,y=rules.cross(z,x),z=z)
        inv = place(local(dict(frame=frame),[0,0,0]),[frame[t][2] for t in "xyz"],
                    [frame[t][0] for t in "xyz"])
        text = (text[:-2]+f'  use side{i} = part("{filename(tool)}")\n'
                +f'  cut{i} = cut(import: side{i}, origin: {inv})\n}}\n')
    disk = path([0,-joint],[0,joint,joint,0])
    text = append(text,place(o,[-t for t in f["y"]],f["x"]),disk,"revolve({plan},axis:y,at:0)")
    return Program(text,*tools)


def audit(record,folder):
    """Verify both sourced cutters, their references and the construction sequence."""
    from replay import lookup
    from worker import validate
    files = set()
    assert lookup(folder)
    for step in record["steps"]:
        name = step["file"]
        files.add(name)
        text = (folder/name).read_text()
        if step["op"]=="box":
            validate(text)
            continue
        assert step["op"] in ("fillet_radii","difference")
        assert text.count(" = cut(import: side")==2 and text.count(" = revolve(")==1
        assert text.count(" = fillet(edges(near:")==1
        assert text.count(" = cut(plan")==1+(step["op"]=="difference")
        other, = step["additional_tools"]
        for child in (step["tool"],other):
            files.add(child)
            tool = (folder/child).read_text()
            assert tool.startswith('partdown 2\npart "Transition cutter"')
            assert tool.count(" = circle(")==4 and tool.count(" = fillet(")==2
            assert tool.count(" = cut(loft: [ring0,ring1,ring2,ring3])")==1
            assert tool.count(" = cut(limit")==2
    assert files=={f.name for f in folder.glob("*.part")}
