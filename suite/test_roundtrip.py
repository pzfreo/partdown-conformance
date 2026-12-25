"""The round trip must read the exact export once from a new path."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from roundtrip import Chain


class TestChain(unittest.TestCase):
    def test_read_contract(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            chain = Chain.__new__(Chain)
            chain.read = False
            chain.export = None
            chain.worker = Mock()
            request = dict(op="read", text="payload\n")
            self.assertIn("crash", chain.build(request, root, 0))
            source = root / "original.step"
            source.write_bytes(b"payload\n")
            chain.worker.build.return_value = {"path": str(source)}
            chain.build({"op": "fillet"}, root, 1)
            with self.assertRaises(ValueError):
                chain.finish()
            self.assertIn("crash", chain.build(dict(request, text="payload"), root, 2))
            dest = Path(chain.build(request, root, 3)["path"])
            self.assertFalse(dest.samefile(source))
            self.assertEqual(dest.read_bytes(), source.read_bytes())
            self.assertIn("crash", chain.build(request, root, 4))
            chain.finish()
            chain.worker.finish.assert_called_once()
            chain.worker.build.assert_called_once()
