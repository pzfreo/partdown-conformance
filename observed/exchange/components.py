"""A flat assembly of placed prisms and an extruded parabolic segment."""
from collections import Counter
from copy import copy
from math import dist
from families.curved_sew import ids
from families.followup import require
from translate import num,vec

EPS=1e-9


def assembly(model,roots):
    reps={}
    for root in roots:
        shape,rep=ids(root)
        product,=model.refs(shape,"PRODUCT_DEFINITION_SHAPE")
        require(product not in reps)
        reps[product]=rep
    parent,=[k for k in reps if model.data[reps[k]].startswith("SHAPE_REPRESENTATION(")]
    top=reps[parent]
    base,*stations,context=model.refs(top,"SHAPE_REPRESENTATION")
    require(len(set(stations))==len(stations))
    placements={}
    unresolved=set()
    for record in model.data.values():
        if not record.startswith("CONTEXT_DEPENDENT_SHAPE_REPRESENTATION("):
            continue
        relation,use=ids(record)
        link,=model.refs(use,"PRODUCT_DEFINITION_SHAPE")
        owner,child=model.refs(link,"NEXT_ASSEMBLY_USAGE_OCCURRENCE")
        require(owner==parent and child!=owner)
        relationship=model.data[relation]
        require("REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION(" in relationship)
        part,root,transform=ids(relationship)
        require(root==top)
        local,station=model.refs(transform,"ITEM_DEFINED_TRANSFORMATION")
        require(station in stations and station not in placements and station not in unresolved)
        # A dangling product reference supplies no solid, even if the
        # occurrence's transform mentions a representation used elsewhere.
        if child not in model.data:
            unresolved.add(station)
            continue
        require(part==reps[child])
        a,_,c=model.refs(part,"ADVANCED_BREP_SHAPE_REPRESENTATION")
        require(local==a and c==context and station not in placements)
        placements[station]=part,model.placement(local)
    require(set(placements) | unresolved == set(stations) and placements)
    lines=['partdown 2','part "Placed components" {']
    for j,key in enumerate(k for k in stations if k in placements):
        part,local=placements[key]
        world=model.placement(key)
        item=copy(model)
        item.rep=part
        def placed(k,kind="CARTESIAN_POINT"):
            p=model.point(k,kind)
            if kind=="CARTESIAN_POINT":
                p=[x-y for x,y in zip(p,local["origin"])]
            def scalar(axis):
                return sum(a*b for a,b in zip(p,local[axis]))
            return tuple((world["origin"][i] if kind=="CARTESIAN_POINT" else 0)+
                         sum(scalar(a)*world[a][i] for a in "xyz") for i in range(3))
        item.point=placed
        parttext=item.solid()
        require(parttext.count(" = extrude(")==1 and parttext.count("  sketch ")==1)
        for line in parttext.splitlines()[2:-1]:
            lines.append(line.replace("plan0",f"plan{j}").replace("body0",f"body{j}").replace("r0_",f"r{j}_"))
    return "\n".join([*lines,"}",""])


def parabola(m,keys):
    uses=Counter()
    curves={}
    surfaces=[]
    for face in keys:
        bound,surf=m.refs(face,"ADVANCED_FACE")
        loop,=m.refs(bound,"FACE_OUTER_BOUND")
        require(m.data[bound].endswith(",.T.)"))
        chain=[]
        for oe in m.refs(loop,"EDGE_LOOP"):
            e,=m.refs(oe,"ORIENTED_EDGE")
            a,b,c=m.refs(e,"EDGE_CURVE")
            require(m.data[e].endswith(",.T.)"))
            forward=m.data[oe].endswith(",.T.)")
            uses[e,forward]+=1
            chain.append((a,b) if forward else (b,a))
            pts=[m.vertex(a),m.vertex(b)]
            if m.data[c].startswith("PARABOLA("):
                axis,=m.refs(c,"PARABOLA")
                frame=m.placement(axis)
                focal=float(m.data[c].rsplit(",",1)[1][:-1])
                ox,oy,z=frame["origin"]
                require(frame["z"]==[0,0,1] and frame["x"]==[1,0,0] and focal>0)
                x=pts[0][0]-ox
                y=pts[1][1]-oy
                require(x>0 and y>0 and abs(y*y-4*focal*x)<EPS)
                require(dist(pts[0],(ox+x,oy-y,z))<EPS and dist(pts[1],(ox+x,oy+y,z))<EPS)
                curves[c]=z,ox,oy,x,y,focal
            else:
                m.trace(c,pts)
        require(all(x[1]==y[0] for x,y in zip(chain,chain[1:]+chain[:1])))
        if m.data[surf].startswith("PLANE("):
            axis,=m.refs(surf,"PLANE")
            f=m.placement(axis)
            require(m.data[face].endswith(",.T.)"))
            for k,_ in chain:
                require(abs(sum((x-y)*n for x,y,n in zip(m.vertex(k),f["origin"],f["z"])))<EPS)
            surfaces.append(tuple(f["z"]))
        else:
            basis,vector=m.refs(surf,"SURFACE_OF_LINEAR_EXTRUSION")
            direction,=m.refs(vector,"VECTOR")
            require(m.point(direction,"DIRECTION")== (0,0,1) and m.data[face].endswith(",.F.)"))
    require(len(uses)==12 and all(uses[e,not f]==v==1 for (e,f),v in uses.items()))
    require(sorted(surfaces)==[(0,0,-1),(0,0,1),(1,0,0)] and len(curves)==2)
    (z,ox,oy,x,y,focal),cap=sorted(curves.values())
    require(cap[0]>z and curves[basis][0]==z and cap[1:]==(ox,oy,x,y,focal))
    return ('partdown 2\npart "Parabolic section" {\n'
            f'  sketch profile on xy({num(z)}) {{\n'
            f'    outline = path({vec([ox+x,oy+y])},spline([{vec([ox,oy])},{vec([ox+x,oy-y])}]))\n'
            '  }\n'
            f'  body = extrude(profile,{num(cap[0]-z)})\n}}\n')


def annulus(m):
    """A coaxial annulus with two toroidal crowns and a recessed flat."""
    relation,=[ids(row) for row in m.data.values() if row.startswith("SHAPE_REPRESENTATION_RELATIONSHIP(")]
    rep,root=relation
    require(root==m.rep)
    body,_=m.refs(rep,"ADVANCED_BREP_SHAPE_REPRESENTATION")
    shell,=m.refs(body,"MANIFOLD_SOLID_BREP")
    faces=m.refs(shell,"CLOSED_SHELL")
    require(len(faces)==6)
    uses=Counter()
    planes=[]
    cylinders=[]
    tori=[]
    for face in faces:
        outer,inner,surf=m.refs(face,"ADVANCED_FACE")
        axis,=ids(m.data[surf])
        f=m.placement(axis)
        require(abs(f["z"][2])==1)
        rims=[]
        for key,kind in ((outer,"FACE_OUTER_BOUND"),(inner,"FACE_BOUND")):
            loop,=m.refs(key,kind)
            oe,=m.refs(loop,"EDGE_LOOP")
            e,=m.refs(oe,"ORIENTED_EDGE")
            a,b,c=m.refs(e,"EDGE_CURVE")
            require(a==b and all(m.data[k].endswith(",.T.)") for k in (e,key)))
            uses[e,m.data[oe].endswith(",.T.)")]+=1
            frame,=m.refs(c,"CIRCLE")
            g=m.placement(frame)
            require(abs(g["z"][2])==1 and dist(g["origin"][:2],(0,0))<EPS)
            radius=float(m.data[c].rsplit(",",1)[1][:-1])
            v=m.vertex(a)
            require(abs(dist(v,g["origin"])-radius)<EPS and abs(v[2]-g["origin"][2])<EPS)
            rims.append((radius,v[2]))
        ox,oy,z=f["origin"]
        same=m.data[face].endswith(",.T.)")
        info=m.data[surf]
        if info.startswith("PLANE("):
            require(same and all(abs(t-z)<EPS for _,t in rims))
            planes.append((z,sorted(r for r,_ in rims),f["z"][2]))
            continue
        require(dist((ox,oy),(0,0))<EPS and f["z"][2]==1)
        if info.startswith("CYLINDRICAL_SURFACE("):
            r=float(info.rsplit(",",1)[1][:-1])
            require(all(abs(x-r)<EPS for x,_ in rims))
            cylinders.append((r,sorted(t for _,t in rims),same))
        else:
            require(same and info.startswith("TOROIDAL_SURFACE("))
            major,minor=map(float,info[:-1].rsplit(",",2)[1:])
            require(major>minor>0 and all(abs(dist(p,(major,z))-minor)<EPS for p in rims))
            tori.append((major,z,minor))
    require(len(uses)==12 and all(uses[k,not f]==v==1 for (k,f),v in uses.items()))
    (low,(a,b),down),(high,(c,d),up)=sorted(planes)
    (ri,(li,hi),inside),(ro,(lo,ho),outside)=sorted(cylinders)
    (mi,zi,si),(mo,zo,so)=sorted(tori)
    require(not inside and outside and down==-1 and up==1 and a<mi<c<d<mo<b)
    require(low<zi<high<zi+si and low<zo<high<zo+so and mi+si<mo-so)
    require(max(abs(x-y) for x,y in ((a,ri),(b,ro),(li,low),(lo,low),(hi,zi),(ho,zo),
                                     (a,mi-si),(b,mo+so)))<EPS)
    require(abs(dist((c,high),(mi,zi))-si)<EPS and abs(dist((d,high),(mo,zo))-so)<EPS)
    return ('partdown 2\npart "Rounded annulus" {\n  sketch meridian on xz(0) {\n'
            f'    rim = path({vec([a,low])},line({vec([b,low])}),line({vec([b,zo])}),'
            f'arc({vec([d,high])},through:{vec([mo,zo+so])}),line({vec([c,high])}),'
            f'arc({vec([a,zi])},through:{vec([mi,zi+si])}))\n'
            '  }\n  body = revolve(meridian,axis:y,at:0)\n}\n')
