"""Optional independent STEP point reader for diagnostic runs only."""

import os
import sys
from contextlib import contextmanager

from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_OUT, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS


@contextmanager
def native_messages_to_stderr():
    # OCCT can write directly to stdout, reserved for the JSON protocol.
    sys.stdout.flush()
    out = os.dup(1)
    try:
        os.dup2(2, 1)
        yield
    finally:
        os.dup2(out, 1)
        os.close(out)


def classify(path, points):
    with native_messages_to_stderr():
        reader = STEPControl_Reader()
        if reader.ReadFile(path) != IFSelect_RetDone or not reader.TransferRoots():
            raise ValueError("STEP import failed")
        shape = reader.OneShape()
        explorer = TopExp_Explorer(shape, TopAbs_SOLID)
        if not explorer.More():
            raise ValueError("no STEP solid")
        solid = TopoDS.Solid_s(explorer.Current())
        explorer.Next()
        if explorer.More():
            raise ValueError("diagnostic requires a single solid")
        classifier = BRepClass3d_SolidClassifier(solid)
        codes = {TopAbs_IN: "i", TopAbs_OUT: "o", TopAbs_ON: "b"}
        states = []
        for point in points:
            classifier.Perform(gp_Pnt(*point), 1e-7)
            states.append(codes.get(classifier.State(), "?"))
        return {"states": "".join(states)}
