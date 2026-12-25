"""Check the high-corner radii and rigid attachments using only the public draw."""
import json
from math import dist, sqrt
from pathlib import Path
import re
import sys


def nums(text):
    return [float(v) for v in re.findall(r"[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?",text)]


def check(folder,row,mode):
    w = row["stock"]["size"]
    assert row["stock"]["frame"] == dict(origin=[0]*3,x=[1,0,0],y=[0,1,0],z=[0,0,1])
    radii = row["radii"]
    R = max(radii)
    joint = sorted(radii)[{"--small":0,"--small-unit":0,"--middle":1}.get(mode,2)]
    k = radii.index(joint)
    assert min(w)>3*R
    index = json.loads((folder/"index.json").read_text())
    assert index["case"]==row["id"]
    entry, = [s for s in index["steps"] if s["op"]=="fillet_radii"]
    text = (folder/entry["file"]).read_text()
    witness, = re.findall(r"mainRound = fillet\((.*)\)",text)
    assert nums(witness)==row["points"][k]+[joint]
    errors = []
    for i in set(range(3))-{k}:
        small = radii[i]>joint
        child, = re.findall(rf'use side{i} = part\("([^"]+)"\)',text)
        support, = re.findall(rf'cut\(import: side{i}, origin: place\((.*)\)\)',text)
        values = nums(support)
        o,z,x = values[:3],values[3:6],values[6:]
        y = [z[j-2]*x[j-1]-z[j-1]*x[j-2] for j in range(3)]
        assert sorted(map(abs,x+y+z))==[0]*6+[1]*3
        def apply(v):
            return [o[j]+sum(c*a[j] for c,a in zip(v,(x,y,z))) for j in range(3)]
        # The selected edge lies on the tool axis in either direction.
        for h in (0,w[i]):
            q = w.copy()
            q[i] = h
            errors.append(dist(apply(q),[0,0,w[i]-h if small else h]))
        for j in set(range(3))-{i}:
            q = w.copy()
            q[j] -= 1
            u,v,h = apply(q)
            assert sorted((u,v))==[0,1] and h==(0 if small else w[i])
        tool = (folder/child).read_text()
        stations = re.findall(r"sketch ring\d on xy\(([^)]+)\).*circle\((.*)\)",tool)
        assert len(stations)==4
        if small:
            for (_,circle),r in zip(stations,[joint]*2+[radii[i]]*2):
                assert nums(circle)==[r,r,r]
            heights = [float(h) for h,_ in stations]
            expected = [joint+5*R/4,11*R/4]
            expected_rolls = [min(r/2,R/4) for r in (joint,radii[i])]
            if mode=="--small-unit":
                delta = radii[i]-joint
                expected = [(3*joint+3*R-radii[i])/2,(joint+3*R+radii[i])/2]
                expected_rolls = [min(joint,delta)/2]*2
                assert abs(heights[2]-heights[1]-delta)<1e-12
            errors.append(dist(heights[1:3],expected))
            assert heights[0]<joint and heights[3]>w[i]+R
            assert heights[1]>2*joint and heights[2]<3*R
            blank, = re.findall(r"sketch blank on xy\(([^)]+)\)",tool)
            depth, = re.findall(r"extrude\(blank,([^)]+)\)",tool)
            assert float(blank)==joint and float(depth)+joint>w[i]
            rolls = re.findall(r"fillet\(edges\(near: .*?\),([^)]*)\)",tool)
            assert list(map(float,rolls))==expected_rolls
            continue
        for (_,circle),r in zip(stations,[radii[i]]*2+[joint]*2):
            assert nums(circle)==[r,r,r]
        heights = [float(h) for h,_ in stations]
        assert heights[0]<0 and heights[-1]>w[i]-joint
        expected = ([w[i]-3*R+radii[i],w[i]-R-radii[i]] if mode=="--fixed" else
                    [w[i]-2.5*R,w[i]-1.5*R])
        if mode in ("--scaled","--middle"):
            ratio = sqrt(1-radii[i]/joint)
            expected = [w[i]-joint*(2+ratio/2),w[i]-joint*(2-ratio/2)]
            assert w[i]-3*R<expected[0]<expected[1]<w[i]-joint
            rolls = re.findall(r"fillet\(edges\(near: .*?\),([^)]*)\)",tool)
            assert list(map(float,rolls))==[radii[i]/2,joint/2]
            errors.append(dist(heights[1:3],expected))
            continue
        if mode=="--unit":
            delta = R-radii[i]
            expected = [w[i]-2*R-delta/2,w[i]-2*R+delta/2]
            assert abs((heights[2]-heights[1])-delta)<1e-12
            rolls = re.findall(r"fillet\(edges\(near: .*?\),([^)]*)\)",tool)
            assert list(map(float,rolls))==[min(radii[i],delta)/2]*2
        if mode=="--long":
            assert radii[i]>=R/3
            expected = [w[i]-3*R+R/4,w[i]-R-R/4]
            rolls = re.findall(r"fillet\(edges\(near: .*?\),([^)]*)\)",tool)
            assert len(rolls)==2 and all(float(t)==R/4 for t in rolls)
        errors.append(dist(heights[1:3],expected))
        assert all(0<float(t)<radii[i] and float(t)<=R/2 for t in
                   re.findall(r"fillet\(edges\(near: .*?\),([^)]*)\)",tool))
    assert max(errors)<1e-12
    return max(errors)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    inputs = {r["id"]:r for r in map(json.loads,sys.stdin) if r["family"]=="fillet-uneven-corners"}
    assert len(inputs)==20
    mode = sys.argv[1] if sys.argv[1] in ("--fixed","--long","--scaled","--small","--middle","--unit","--small-unit") else None
    folders = [p for arg in sys.argv[1:] if arg!=mode for p in (Path(arg)/"cases").iterdir()
               if mode!="--unit" or p.name.startswith("fillet-uneven-corners-")]
    assert len(set(p.name for p in folders))==len(folders)
    if mode=="--unit":
        assert len(folders)==3
    print(len(folders),"cases, maximum attachment or station error in mm",
          max(check(p,inputs[p.name],mode) for p in folders))
