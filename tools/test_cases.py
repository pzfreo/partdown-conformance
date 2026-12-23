import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from check_partdown_cases import check


class Corpus(unittest.TestCase):
    def test_inventory(self):
        rows = json.loads(Path("cases/manifest.json").read_text())["entries"]
        self.assertEqual(len(rows), 387)
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        self.assertEqual(len({r["family"] for r in rows}), 23)
        self.assertEqual(sum(r["area"] is not None for r in rows), 301)
        self.assertEqual({p.stem for p in Path("cases").glob("*.part")},
                         {r["stem"] for r in rows})
        for r in rows:
            self.assertGreater(r["volume"], 0)
            self.assertGreater(r["volume_limit"], 0)

    def test_wrong_solid(self):
        entry = json.loads(Path("cases/manifest.json").read_text())["entries"][0]
        args = SimpleNamespace(steps=Path("."), build=False, verifier="measure")
        with patch("check_partdown_cases.subprocess.run") as run:
            run.return_value.stdout = b"2 10"
            self.assertEqual(check(entry, args)["status"], "pass")
            run.return_value.stdout = b"5.25 23"
            self.assertEqual(check(entry, args)["status"], "volume+area")

    def test_reader(self):
        # Run after building partdown-measure. No compiler needed.
        with tempfile.TemporaryDirectory() as d:
            args = SimpleNamespace(steps=Path(d), build=False,
                                   verifier="target/release/partdown-measure")
            entry = {"stem": "bad"}
            self.assertEqual(check(entry, args)["status"], "read")
            (args.steps / "bad.step").write_text("invalid STEP")
            self.assertEqual(check(entry, args)["status"], "read")


if __name__ == "__main__":
    unittest.main()
