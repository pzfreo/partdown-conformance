"""Unscored, independently constructed loose rings."""
import unittest

from worker import Gap
from families.sewing import fit


class Sew(unittest.TestCase):
    def setUp(self):
        lower = [[0,0,0], [3,0,0], [0,4,0]]
        upper = [[x,y,5] for x,y,z in lower]
        walls = [[lower[i-1], lower[i], upper[i], upper[i-1]] for i in range(3)]
        self.faces = [walls[2][::-1], [[x,y,5.0001] for x,y,z in upper],
                      walls[0], [[x,y,-0.0001] for x,y,z in lower], walls[1]]

    def test_flips_and_shuffled_faces(self):
        _, outline, height = fit(self.faces, 0.002)
        self.assertEqual(float(height), 5)
        self.assertEqual(outline.count("line("), 2)

    def test_gap(self):
        with self.assertRaises(Gap):
            fit(self.faces, 0.00001)

    def test_missing_wall(self):
        with self.assertRaises(Gap):
            fit(self.faces[:-1], 0.002)

    def test_wrong_wall(self):
        self.faces[-1] = self.faces[0]
        with self.assertRaises(Gap):
            fit(self.faces, 0.002)


if __name__ == "__main__":
    unittest.main()
