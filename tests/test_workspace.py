import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from workspace import Workspace


class WorkspaceTests(unittest.TestCase):
    def test_persistence_and_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "workspace.sqlite"
            evidence = {"data": {"data": {"disease": {"associatedTargets": {"rows": [
                {"target": {"approvedSymbol": "KRAS"}}]}}}}}
            sid = Workspace(path).create("Research question", evidence)["id"]
            ws = Workspace(path)
            self.assertEqual(ws.get(sid)["evidence"], evidence)
            ws.review(sid, "KRAS", "investigate", "Check literature")
            ws.review(sid, "KRAS", "defer", "Need more evidence")
            self.assertEqual(len(Workspace(path).get(sid)["reviews"]), 2)
            with self.assertRaises(ValueError):
                ws.review(sid, "UNKNOWN", "investigate", "")
            with self.assertRaises(KeyError):
                ws.get("missing")
