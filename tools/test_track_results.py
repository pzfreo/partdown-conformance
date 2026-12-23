"""Guard the per-program comparison against replaced or incomplete inputs."""

import json
import tempfile
import unittest
from pathlib import Path

from track_results import compare


class Track(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ref = [{"stem": n, "test": "fixture", "volume": 1} for n in ("a", "b")]
        self.old = [
            dict(self.ref[0], status="pass", actual={"volume": 1}),
            dict(self.ref[1], status="build"),
        ]

    def run_check(self, rows):
        paths = []
        for name, entries in zip(
            ("manifest", "prior", "latest"), (self.ref, self.old, rows), strict=True
        ):
            path = self.root / name
            path.write_text(json.dumps({"entries": entries}))
            paths.append(path)
        return compare(*paths, self.root / "changes.csv")

    def test_different_programs_cannot_cancel(self):
        self.assertFalse(
            self.run_check(
                [
                    dict(self.ref[0], status="build"),
                    dict(self.ref[1], status="pass", actual={"volume": 1}),
                ]
            )
        )
        self.assertTrue(self.run_check(self.old[::-1]))

    def test_bad_input(self):
        for rows in (
            self.old[:1],
            self.old * 2,
            [self.old[0], dict(self.old[1], volume=2)],
            [self.old[0], dict(self.old[1], status="pass")],
        ):
            with self.assertRaises(ValueError):
                self.run_check(rows)


if __name__ == "__main__":
    unittest.main()
