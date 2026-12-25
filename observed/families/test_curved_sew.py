"""Shape recognition and boundary rejection using public fixture inputs only."""
from pathlib import Path
import unittest

from worker import Gap
from families.curved_sew import render

FIXTURES = Path(__file__).resolve().parents[2]/"upstream/suite/fixtures/step"


def read(name):
    return (FIXTURES/(name+".stp")).read_text()


def sew(text):
    return render(dict(op="read", sew=0.002, text=text))


class SewCurves(unittest.TestCase):
    def test_dimensions_from_geometry(self):
        text = read("ball-as-one-face")
        # Change the entire control net, seam and vertices, leaving header alone.
        larger = text.replace("5.,","7.,").replace("5.))","7.))")
        self.assertIn("through:[7.0,0]", sew(larger))

    def test_rational_weight(self):
        text = read("ball-as-one-face")
        with self.assertRaises(Gap):
            sew(text.replace("0.5000000000000001","0.51",1))

    def test_unpaired_circle(self):
        text = read("cone-as-one-face-and-its-base")
        with self.assertRaises(Gap):
            sew(text.replace("#56,.F.","#56,.T."))

    def test_lens_surface_must_meet_its_edges(self):
        text = read("lens-prism-faces")
        with self.assertRaises(Gap):
            sew(text.replace("#59=CARTESIAN_POINT('',(0.,3.,0.))",
                             "#59=CARTESIAN_POINT('',(0.,4.,0.))"))

    def test_coincident_ends_do_not_merge_lens_arcs(self):
        self.assertEqual(sew(read("lens-prism-faces")).count("spline("),2)


if __name__ == "__main__":
    unittest.main()
