import sys

from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import (
    TopAbs_EDGE,
    TopAbs_FACE,
    TopAbs_SHELL,
    TopAbs_SOLID,
    TopAbs_VERTEX,
    TopAbs_WIRE,
)
from OCP.TopExp import TopExp_Explorer

for path in sys.argv[1:]:
    r = STEPControl_Reader()
    if r.ReadFile(path) != IFSelect_RetDone or not r.TransferRoots():
        raise ValueError(f"Cannot import {path}")
    s = r.OneShape()
    a = BRepCheck_Analyzer(s, True)
    print(path, a.IsValid())
    for kind in [
        TopAbs_SOLID,
        TopAbs_SHELL,
        TopAbs_FACE,
        TopAbs_WIRE,
        TopAbs_EDGE,
        TopAbs_VERTEX,
    ]:
        e = TopExp_Explorer(s, kind)
        i = 0
        while e.More():
            i += 1
            sub = e.Current()
            res = a.Result(sub)
            status = [p.name for p in res.Status() if p.name != "BRepCheck_NoError"]
            res.InitContextIterator()
            while res.MoreShapeInContext():
                status.extend(
                    p.name for p in res.StatusOnShape() if p.name != "BRepCheck_NoError"
                )
                res.NextShapeInContext()
            if status:
                print(kind.name, i, status)
            e.Next()
