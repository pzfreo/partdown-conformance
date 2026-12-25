"""Checks for the transport, selection, recording and recovery boundaries."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

from compare import compare
from protocol import digest
from replay import Replay, invoke, lookup
from run import check_report, resume, write


class SuiteTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)

    def test_nested_step(self):
        request = {
            "op": "difference",
            "a": {"text": "blob", "op": "read"},
            "b": {"kind": "box"},
        }
        expected = (
            b'{"a":{"op":"read","text":"<step>"},"b":{"kind":"box"},"op":"difference"}'
        )
        self.assertEqual(digest(request), hashlib.sha256(expected).hexdigest())
        self.assertEqual(request["a"]["text"], "blob")

    def test_repeat(self):
        from record import Recorder

        r = Recorder(self.root)
        request = {"kind": "cylinder"}
        r.record(request, "partdown 2\n", None)
        r.record({"op": "union"}, None, "cannot translate")
        r.record(request, "partdown 2\n", None)
        r.finish()
        steps = json.loads((self.root / "index.json").read_text())["steps"]
        self.assertEqual(len(steps), 3)
        self.assertEqual(steps[0], steps[2])
        self.assertEqual(steps[0]["file"], "01-cylinder.part")
        self.assertEqual(len(lookup(self.root)), 2)
        self.assertEqual(
            Replay(self.root).build({"op": "union"}, self.root, 1),
            {"unsupported": "cannot translate"},
        )

    def test_direct_decline(self):
        from record import Recorder
        from unittest.mock import patch

        for mode, source, key in [
            ("direct", "partdown 2\n", "failed"),
            ("direct", None, "unsupported"),
            ("", "partdown 2\n", "unsupported"),
        ]:
            def decline(request, *args, record, **kwargs):
                record(request, source, "gap")
                return {"unsupported": "gap"}

            with patch.dict("os.environ", {"PARTDOWN_COVERAGE_TRIAL": mode}), \
                    patch("record.worker.run", side_effect=decline), \
                    patch.object(sys, "argv", ["record.py", "dummy"]):
                result = Recorder(self.root).build({"kind": "box"}, self.root, 0)
                self.assertEqual(result, {key: "gap"})

    def test_live_timeout(self):
        from record import worker
        from subprocess import TimeoutExpired
        from unittest.mock import patch

        program = (Path(__file__).resolve().parents[1] /
                   "diagnostics/transverse-helix/spiralXY.part").read_text()
        with patch("live_build.subprocess.run", side_effect=TimeoutExpired([], 60)):
            result = worker.run({"kind":"sweep_path"}, "dummy", self.root, 0,
                                render=lambda request: program)
        self.assertEqual(result, {"timeout":"compiler timeout"})

    def test_cutter(self):
        from record import Recorder, worker

        example = Path(__file__).resolve().parents[1] / "diagnostics/attached-cutter"
        tool = (example / "cavity.part").read_text()
        name = "tool-" + hashlib.sha256(tool.encode()).hexdigest() + ".part"
        text = (example / "keep.part").read_text().replace("cavity.part", name)
        from unittest.mock import patch
        archive = self.root / "archive"
        archive.mkdir()
        program = worker.Program(text, tool)
        with patch.dict("os.environ", {"PARTDOWN_OBSERVED_SOURCES": str(archive)}), \
                patch.object(worker, "build", return_value={"empty": True}):
            worker.run({"kind": "screw"}, "dummy", self.root, 0, render=lambda _: program)
        self.assertEqual((archive / name).read_text(), tool)
        entry_name = hashlib.sha256(text.encode()).hexdigest() + ".part"
        self.assertEqual((archive / entry_name).read_text(), text)
        recorder = Recorder(self.root)
        for _ in range(2):
            recorder.record({"kind": "screw"}, worker.Program(text, tool), None)
        recorder.finish()
        entry, = lookup(self.root).values()
        self.assertEqual(entry["tool"], name)
        path = self.root / name
        self.assertEqual(path.read_text(), tool)
        path.write_text(tool + " ")
        with self.assertRaisesRegex(ValueError, "invalid case cutter"):
            lookup(self.root)
        path.unlink()
        with self.assertRaisesRegex(ValueError, "invalid case cutter"):
            lookup(self.root)
        path.symlink_to(example / "cavity.part")
        with self.assertRaisesRegex(ValueError, "invalid case cutter"):
            lookup(self.root)

    def test_multiple_cutters(self):
        from record import Recorder, worker
        children = [(Path(__file__).resolve().parents[1] / "diagnostics/loft-reflection"
                     / name).read_text() for name in ("up.part","down.part")]
        names = ["tool-"+hashlib.sha256(s.encode()).hexdigest()+".part" for s in children]
        text = '\n'.join(f'  use side{i} = part("{name}")' for i,name in enumerate(names))
        recorder = Recorder(self.root)
        recorder.record({"op":"direct","action":"fillet_radii"}, worker.Program(text,*children), None)
        recorder.finish()
        entry, = lookup(self.root).values()
        self.assertEqual([entry["tool"],*entry["additional_tools"]],names)
        (self.root/names[1]).write_text(children[0])
        with self.assertRaisesRegex(ValueError,"invalid case cutter"):
            lookup(self.root)

    def test_mesh_sibling(self):
        from record import Recorder, worker
        program = worker.MeshProgram(b"ZmFjZXRz")
        recorder = Recorder(self.root)
        request = {"op":"read","text":"mesh"}
        recorder.record(request,program,None)
        recorder.finish()
        entry, = lookup(self.root).values()
        self.assertEqual(entry["mesh"],program.filename)
        asset = self.root/program.filename
        binary = asset.with_suffix("")
        binary.write_bytes(b"shadow")
        with self.assertRaisesRegex(ValueError,"invalid STL sibling"):
            lookup(self.root)
        with self.assertRaisesRegex(ValueError,"ambiguous STL sibling"):
            program.write_tool(self.root)
        binary.unlink()
        asset.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"invalid STL sibling"):
            lookup(self.root)
        with self.assertRaisesRegex(ValueError,"conflicting STL sibling"):
            program.write_tool(self.root)

    def test_nested_cutters(self):
        from record import Recorder, worker
        examples = Path(__file__).resolve().parents[1]/"diagnostics/nested-cutter"
        child = (examples/"notch.part").read_text()
        name = "tool-"+hashlib.sha256(child.encode()).hexdigest()+".part"
        window = (examples/"window.part").read_text().replace("notch.part",name)
        tool = worker.Program(window,child)
        frame = (examples/"frame.part").read_text().replace("window.part",
                    "tool-"+hashlib.sha256(tool.encode()).hexdigest()+".part")
        recorder = Recorder(self.root)
        recorder.record({"op":"difference"},worker.Program(frame,tool),None)
        recorder.finish()
        self.assertEqual(len(lookup(self.root)),1)
        target = self.root/name
        self.assertEqual(target.read_text(),child)
        target.write_text(child+" ")
        with self.assertRaisesRegex(ValueError,"invalid nested cutter"):
            lookup(self.root)
        target.unlink()
        with self.assertRaisesRegex(ValueError,"invalid nested cutter"):
            lookup(self.root)
        target.symlink_to(examples/"notch.part")
        with self.assertRaisesRegex(ValueError,"invalid nested cutter"):
            lookup(self.root)

    def test_missing(self):
        self.assertEqual(
            Replay(self.root).build({}, self.root, 0),
            {"unsupported": "no program recorded"},
        )

    def test_malformed(self):
        (self.root / "index.json").write_text("[]")
        self.assertIn("crash", Replay(self.root).build({}, self.root, 0))

    def test_driver(self):
        def driver(code, timeout=2):
            return invoke(
                [sys.executable, "-c", code],
                self.root / "x.part",
                self.root / "x.step",
                timeout,
            )

        self.assertEqual(driver("""print('{"empty":true}')"""), {"empty": True})
        self.assertEqual(driver("""print('{"refused":"no"}')"""), {"failed": "no"})
        self.assertEqual(driver("""print('{"crash":"bad"}')"""), {"crash": "bad"})
        self.assertIn("crash", driver("exit(1)"))
        self.assertIn("timeout", driver("import time; time.sleep(10)", 0.05))
        with self.assertRaises(ValueError):
            driver("""print('{"step":true}')""")
        with self.assertRaises(ValueError):
            driver("""print('{"empty":true}');print('{}')""")
        step = driver(
            """import sys;open(sys.argv[2],'w').write('STEP');print('{"step":true}')"""
        )
        self.assertEqual(Path(step["path"]).read_text(), "STEP")

    def test_receipt(self):
        report = dict(
            suite="1",
            contract="1",
            kernel=dict(name="partdown-observed", tolerance=1e-7),
            tolerance=1e-7,
            cases=[dict(id=k, outcome="pass", result="1e-7") for k in "ab"],
        )
        self.assertEqual(len(check_report(report, list("ab"), list("ba"), "1")), 2)
        with self.assertRaises(ValueError):
            check_report(report, list("ba"), list("ba"), "1")
        report["tolerance"] = 1e-6
        with self.assertRaises(ValueError):
            check_report(report, list("ab"), list("ba"), "1")

    def test_resume(self):
        items = {
            "a": dict(category="x", excluded=""),
            "b": dict(category="y", excluded="reason"),
        }
        saved = resume(self.root, items, {"driver": "a"})
        saved["a"] = ("fail", "fail", "detail")
        write(self.root, items, saved)
        self.assertEqual(resume(self.root, items, {"driver": "a"}), saved)
        with self.assertRaises(ValueError):
            resume(self.root, items, {"driver": "b"})

    def test_comparison(self):
        a, b = self.root / "a", self.root / "b"
        a.write_text("id,outcome\nx,pass\ny,fail\n")
        b.write_text("id,outcome\nx,fail\ny,pass\n")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertTrue(compare(a, b))
            self.assertFalse(compare(a, a))
        self.assertIn("x\tpass\tfail", output.getvalue())


if __name__ == "__main__":
    unittest.main()
