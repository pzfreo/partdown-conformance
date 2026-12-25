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

    def fixture(self, name):
        return (ROOT/"upstream/suite/fixtures/step"/(name+".stp")).read_text()

    def test_off_plane_control_point(self):
        data = self.fixture("slab-top-bezier")
        changed = data.replace("(10.,10.,6.5)", "(10.,10.,6.501)")
        self.assertNotEqual(data,changed)
        with self.assertRaises(worker.Gap):
            render(dict(op="read",text=changed))

    def test_file_uncertainty_does_not_move_the_vertices(self):
        data = self.fixture("slab-with-spline-top")
        self.assertEqual(render(dict(op="read",text=data)),
                         render(dict(op="read",text=self.fixture("slab-top-uniform"))))
        with self.assertRaises(worker.Gap):
            render(dict(op="read",text=data.replace("LENGTH_MEASURE(1.E-5)",
                                                    "LENGTH_MEASURE(1.E-7)")))

    def test_bound_sense(self):
        regular = self.fixture("half-ball-rim-through-the-poles")
        reversed_both = self.fixture("half-ball-bounds-flagged-false")
        self.assertEqual(render(dict(op="read",text=regular)),
                         render(dict(op="read",text=reversed_both)))
        changed = reversed_both.replace("#28,.F.", "#28,.T.")
        with self.assertRaises(worker.Gap):
            render(dict(op="read",text=changed))

    def test_nested_digest(self):
        with patch.dict(os.environ,PARTDOWN_EXCHANGE="read"):
            for op in ("chamfer","fillet"):
                self.assertNotEqual(digest(dict(op=op,a=box(2))),digest(dict(op=op,a=box(4))))

    def test_digest(self):
        with patch.dict(os.environ,PARTDOWN_EXCHANGE="read"):
            self.assertNotEqual(digest(box(2)),digest(box(4)))


if __name__ == "__main__":
    unittest.main()
