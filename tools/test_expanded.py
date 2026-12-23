"""Controls for coverage and the independent benchmark scorer."""

import csv
import json
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from check_partdown_cases import check
from translate import Gap, booleans, loop, similarity, sweep, translate


class Expanded(unittest.TestCase):
    def test_ledger(self):
        with Path("coverage.tsv").open() as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        self.assertEqual(len(rows), 5217)
        self.assertEqual(len({x["id"] for x in rows}), len(rows))
        self.assertEqual(
            Counter(x["category"] for x in rows),
            {
                "booleans": 1494,
                "fillets": 1348,
                "modify": 772,
                "constructions": 589,
                "chamfers": 420,
                "queries": 359,
                "step": 179,
                "parts": 56,
            },
        )
        self.assertTrue(all(r["programs"] or r["first_gap"] != "-" for r in rows))
        intersections = {
            r["id"] for r in rows if "intersection" in r["programs"].split(",")
        }
        original = json.loads(Path("cases/manifest.json").read_text())
        self.assertTrue({e["id"] for e in original["entries"]} <= intersections)

    def test_box_pair(self):
        frame = {"x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1], "origin": [0, 0, 0]}
        a = {"kind": "box", "frame": frame, "size": [2, 2, 2], "volume": 8, "area": 24}
        b = dict(
            a, frame=dict(frame, origin=[1, 0, 0]), size=[3, 2, 2], volume=12, area=32
        )
        c = {
            "a": a,
            "b": b,
            "iv": 4,
            "ia": 16,
            "itself": False,
            "small": False,
            "many": None,
            "mirror": None,
        }
        rows = {r["operation"]: r["volume"] for _, r in booleans(c, [])}
        self.assertEqual(rows, {"union": 16, "intersection": 4, "a-b": 4, "b-a": 8})
        reflected, _ = similarity(a, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 0]])
        self.assertEqual(reflected["frame"]["origin"], [0, 0, -2])

    def test_linear_subtraction_keeps_the_source_prism(self):
        frame = {"origin": [3, -7, 2], "x": [1, 0, 0], "z": [0, -1, 0]}
        for solid in [
            {"kind": "box", "size": [2, 4, 3.5]},
            {"kind": "cylinder", "radius": 2, "height": 3.5},
            {"kind": "extrude", "height": 3.5, "profile": [[
                {"line": [[0, 0], [3, 0]]},
                {"line": [[3, 0], [1, 2]]},
                {"line": [[1, 2], [0, 0]]},
            ]]},
        ]:
            with self.subTest(kind=solid["kind"]):
                solid["frame"] = frame
                sketch, cut = sweep(solid, "tool", "cut")
                # Keep the same profile, axes and local interval [0, 3.5].
                self.assertEqual(cut, "cut(tool,from:-3.5,depth:3.5)")
                self.assertEqual(sweep(solid, "tool", "join"),
                                 (sketch, "extrude(tool,3.5)"))
                self.assertEqual(sweep(solid, "tool", "intersection"),
                                 (sketch, "cut(tool,from:0,depth:3.5,outside:true)"))

    def test_no_lost_invalidity(self):
        arc = {"arc": {"center": [0, 0], "radius": 1, "start": 0, "sweep": 7.85}}
        self.assertEqual(loop([arc]).count("arc("), 3)
        invalid = {
            "test": "constructions/rejects",
            "family": "invalid-constructions",
            "a": {"profile": [[], []], "kind": "extrude"},
            "b": {},
            "feature": None,
            "sound": False,
            "limit": False,
            "loft": False,
            "refuse": True,
        }
        with self.assertRaises(Gap):
            list(translate(invalid, []))

    def test_probe_and_rejection_controls(self):
        args = SimpleNamespace(
            steps=Path("."),
            build=False,
            verifier="measure",
            compiler="uppart",
            cases=Path("."),
        )
        entry = {
            "stem": "control",
            "volume": None,
            "area": None,
            "points": [[[0, 0, 0], "In"]],
            "bbox": [[0, 0, 0], [1, 1, 1]],
        }
        with patch("check_partdown_cases.subprocess.run") as run:
            run.return_value.stdout = b"1 6\n0 0 0 1 1 1\nIn\n"
            self.assertEqual(check(entry, args)["status"], "pass")
            run.return_value.stdout = b"1 6\n0 0 0 1 1 2\nUnknown\n"
            self.assertEqual(check(entry, args)["status"], "bounds+points")
            bad = {"stem": "missing-control", "reject": True}
            self.assertEqual(check(bad, args)["status"], "unobserved")
            args.build = True
            for code, reason, want in [
                (1, "expected positive length", "pass"),
                (1, "syntax error", "build"),
                (-9, "expected positive length", "build"),
            ]:
                run.side_effect = subprocess.CalledProcessError(
                    code, [], stderr=("test.part:" + reason).encode()
                )
                self.assertEqual(check(bad, args)["status"], want)


if __name__ == "__main__":
    unittest.main()
