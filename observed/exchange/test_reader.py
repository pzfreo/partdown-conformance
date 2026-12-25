"""Independent mesh controls. Reorder triangles, vary height and break incidence."""
from pathlib import Path
import sys
import unittest
import os
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"suite"),str(ROOT/"observed")]
import worker
from exchange.reader import render
from protocol import digest


def box(h, omit=False):
    vertices = [(0,0),(5,0),(5,3),(0,3)]
    points = [(*p,z) for z in (0,h) for p in vertices]
    faces = [(1,4,3,2),(5,6,7,8),(1,2,6,5),(2,3,7,6),(3,4,8,7),(4,1,5,8)]
    tris = [t for a,b,c,d in faces for t in ((a,b,c),(a,c,d))]
    if omit:
        tris.pop()
    def fmt(items):
        return ",".join(str(t).replace(" ","") for t in items)
    return dict(op="read",text=f"""ISO-10303-21;
HEADER;
FILE_SCHEMA(('AP242_MANAGED_MODEL_BASED_3D_ENGINEERING_MIM_LF {{ 1 0 10303 442 1 1 4 }}'));
ENDSEC;
DATA;
#1=SHAPE_DEFINITION_REPRESENTATION(#2,#5);
#3=(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.));
#5=TESSELLATED_SHAPE_REPRESENTATION('',(#7),#4);
#7=TESSELLATED_SOLID('',(#8),$);
#8=TRIANGULATED_FACE('',#9,0,(),$,(),({fmt(reversed(tris))}));
#9=COORDINATES_LIST('',8,({fmt(points)}));
ENDSEC;
END-ISO-10303-21;
""")


class ReaderTests(unittest.TestCase):
    def test_input_controls_geometry(self):
        self.assertNotEqual(render(box(2)),render(box(4)))

    def test_open_mesh(self):
        with self.assertRaises(worker.Gap):
            render(box(2,True))

    def test_digest(self):
        with patch.dict(os.environ,PARTDOWN_EXCHANGE="read"):
            self.assertNotEqual(digest(box(2)),digest(box(4)))


if __name__ == "__main__":
    unittest.main()
